
from datetime import datetime
from zoneinfo import ZoneInfo

from app.calculations.birth_chart_service import (
    generate_birth_chart,
    print_birth_chart
)


def test_generate_birth_chart_with_nine_grahas():

    # Kothagudem birth details
    birth_datetime = datetime(
        1978, 9, 14,
        7, 30,
        tzinfo=ZoneInfo("Asia/Kolkata")
    )

    chart = generate_birth_chart(
        birth_datetime=birth_datetime,
        latitude=17.5511,
        longitude=80.6178,
        birth_place="Kothagudem, Telangana",
        ayanamsha_mode="mean"
    )

    print_birth_chart(chart)

    # --------------------------------------------------------
    # 1. Total Grahas
    # --------------------------------------------------------

    assert chart["total_planets"] == 9
    assert chart["total_grahas"] == 9
    assert len(chart["planets"]) == 9

    # --------------------------------------------------------
    # 2. Twelve houses
    # --------------------------------------------------------

    assert chart["total_houses"] == 12
    assert len(chart["houses"]) == 12

    # --------------------------------------------------------
    # 3. Ayanamsha
    # --------------------------------------------------------

    assert chart["ayanamsha_mode"] == "Mean Lahiri"

    # --------------------------------------------------------
    # 4. Verify all nine Grahas
    # --------------------------------------------------------

    expected_grahas = {
        "Sun",
        "Moon",
        "Mercury",
        "Venus",
        "Mars",
        "Jupiter",
        "Saturn",
        "Rahu",
        "Ketu"
    }

    actual_grahas = {
        planet["planet"]
        for planet in chart["planets"]
    }

    assert actual_grahas == expected_grahas

    # --------------------------------------------------------
    # 5. Validate planetary details
    # --------------------------------------------------------

    for planet in chart["planets"]:

        assert 1 <= planet["house"] <= 12
        assert 1 <= planet["pada"] <= 4
        assert planet["rashi"] is not None
        assert planet["nakshatra"] is not None

    # --------------------------------------------------------
    # 6. Validate Rahu and Ketu
    # --------------------------------------------------------

    for planet in chart["planets"]:

        if planet["planet"] in ("Rahu", "Ketu"):

            assert planet["dignity"] == "Not Configured"

            assert 0 <= planet["sidereal_longitude"] < 360

    # --------------------------------------------------------
    # 7. Validate lunar node metadata
    # --------------------------------------------------------

    nodes = chart["lunar_nodes"]

    assert nodes["calculation_method"] == "Mean Lunar Node"

    assert nodes["rahu"]["planet"] == "Rahu"
    assert nodes["ketu"]["planet"] == "Ketu"

    node_separation = (
        nodes["ketu"]["tropical_longitude"]
        - nodes["rahu"]["tropical_longitude"]
    ) % 360

    assert abs(node_separation - 180.0) < 1e-8

    # --------------------------------------------------------
    # 8. Validate house assignments
    # --------------------------------------------------------

    assert all(
        len(house["planets"]) >= 0
        for house in chart["houses"]
    )

    # --------------------------------------------------------
    # 9. Validate astronomy metadata
    # --------------------------------------------------------

    assert chart["astronomy"]["ephemeris"] == "JPL DE440s"

    assert chart["astronomy"]["selected_ayanamsha"] > 0

    # --------------------------------------------------------
    # 10. Validate Vimshottari Dasha integration
    # --------------------------------------------------------

    assert "vimshottari_dasha" in chart

    dasha = chart["vimshottari_dasha"]

    assert dasha["calculation"] == "Vimshottari Dasha"

    # Verify that Dasha uses the actual D1 Moon longitude.

    moon_longitude = next(
        planet["sidereal_longitude"]
        for planet in chart["planets"]
        if planet["planet"] == "Moon"
    )

    assert dasha["moon_sidereal_longitude"] == moon_longitude

    # Verify birth Mahadasha lord.

    expected_dasha_lords = {
        "Ketu",
        "Venus",
        "Sun",
        "Moon",
        "Mars",
        "Rahu",
        "Jupiter",
        "Saturn",
        "Mercury"
    }

    assert dasha["birth_mahadasha"] in expected_dasha_lords

    assert (
        dasha["birth_nakshatra_lord"]
        == dasha["birth_mahadasha"]
    )

    # Verify birth Mahadasha balance.

    assert dasha["birth_mahadasha_balance_years"] > 0

    assert (
        dasha["birth_mahadasha_balance_years"]
        <= 20
    )

    # Verify complete Mahadasha sequence.

    mahadashas = dasha["mahadashas"]

    assert len(mahadashas) == 9

    assert (
        mahadashas[0]["lord"]
        == dasha["birth_mahadasha"]
    )

    # Verify Mahadasha dates.

    for mahadasha in mahadashas:

        assert mahadasha["start_date"] < mahadasha["end_date"]

        assert len(mahadasha["antardashas"]) >= 1

        # Verify Antardasha dates.

        for antardasha in mahadasha["antardashas"]:

            assert (
                antardasha["start_date"]
                < antardasha["end_date"]
            )

    # Verify Mahadasha date continuity.

    for index in range(len(mahadashas) - 1):

        assert (
            mahadashas[index]["end_date"]
            == mahadashas[index + 1]["start_date"]
        )

    print("\nVIMSHOTTARI DASHA INTEGRATION TEST PASSED")

    print("\nCOMPLETE BIRTH CHART TEST PASSED")

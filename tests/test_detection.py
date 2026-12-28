import pytest

from app.detection import (
    detect_brownout,
    detect_onu_los,
    detect_optical_high_loss,
    detect_pppoe_drop,
    estimate_fault_km,
)


def test_onu_los_alerts_only_non_online():
    alerts = detect_onu_los([{"onu_id": "a", "status": "ONLINE"}, {"onu_id": "b", "status": "LOS"}])
    assert len(alerts) == 1 and alerts[0].subject == "b"

def test_pppoe_drop_threshold_and_severity():
    assert detect_pppoe_drop(950, 1000, 10) is None
    assert detect_pppoe_drop(850, 1000, 10).severity == "warning"
    assert detect_pppoe_drop(600, 1000, 10).severity == "critical"

def test_pppoe_zero_baseline_ignored():
    assert detect_pppoe_drop(0, 0) is None

def test_optical_high_loss_thresholds():
    assert detect_optical_high_loss(-24.0) is None
    assert detect_optical_high_loss(-26.0).severity == "warning"
    assert detect_optical_high_loss(-29.0).severity == "critical"

def test_brownout_detection():
    assert detect_brownout(49.0, 48.0) is None
    assert detect_brownout(46.0, 48.0).severity == "critical"

def test_otdr_distance_estimate():
    assert estimate_fault_km(12400) == pytest.approx(12.4)
    assert estimate_fault_km(12000, 400) == pytest.approx(12.4)

def test_negative_distance_rejected():
    with pytest.raises(ValueError):
        estimate_fault_km(-10)

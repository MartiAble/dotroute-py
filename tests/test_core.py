import pytest

from dotroute import delete, exists, flatten, get, parse_path, set_, unflatten


def test_parse_path_with_dict_and_list_segments():
    assert parse_path("users[0].profile.name") == ["users", 0, "profile", "name"]


def test_parse_path_with_escaped_dot():
    assert parse_path(r"meta\.version.current") == ["meta.version", "current"]


def test_get_returns_nested_value():
    payload = {"users": [{"profile": {"name": "Ada"}}]}
    assert get(payload, "users[0].profile.name") == "Ada"


def test_get_supports_default_when_missing():
    assert get({}, "missing.path", default="fallback") == "fallback"


def test_exists_reports_presence():
    payload = {"users": [{"name": "Ada"}]}
    assert exists(payload, "users[0].name") is True
    assert exists(payload, "users[1].name") is False


def test_set_creates_intermediate_dicts_and_lists():
    payload = {}
    set_(payload, "users[0].profile.name", "Ada")
    assert payload == {"users": [{"profile": {"name": "Ada"}}]}


def test_set_overwrites_existing_value():
    payload = {"users": [{"name": "Ada"}]}
    set_(payload, "users[0].name", "Grace")
    assert payload["users"][0]["name"] == "Grace"


def test_delete_removes_existing_value():
    payload = {"users": [{"name": "Ada", "role": "admin"}]}
    delete(payload, "users[0].role")
    assert payload == {"users": [{"name": "Ada"}]}


def test_delete_raises_for_missing_path():
    with pytest.raises(KeyError):
        delete({}, "users[0]")


def test_flatten_handles_nested_dicts_lists_and_escaped_keys():
    payload = {
        "meta.version": {"current": 1},
        "users": [{"name": "Ada"}, {"name": "Grace"}],
    }
    assert flatten(payload) == {
        r"meta\.version.current": 1,
        "users[0].name": "Ada",
        "users[1].name": "Grace",
    }


def test_unflatten_recreates_nested_data():
    flat = {
        "users[0].name": "Ada",
        "users[0].skills[0]": "python",
        "users[0].skills[1]": "testing",
        "users[1].name": "Grace",
    }
    assert unflatten(flat) == {
        "users": [
            {"name": "Ada", "skills": ["python", "testing"]},
            {"name": "Grace"},
        ]
    }


def test_flatten_keep_empty_preserves_empty_containers():
    payload = {"users": [], "meta": {}}
    assert flatten(payload, keep_empty=True) == {"users": [], "meta": {}}

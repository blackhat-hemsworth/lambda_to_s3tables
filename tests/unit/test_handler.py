import pytest
import pyarrow as pa

from stream_to_iceberg.code import helpers


@pytest.fixture()
def pyarrow_schema_id():
    return pa.schema(
        [
            pa.field("col1", pa.string()),
            pa.field("COL2", pa.null()),
            pa.field("table_name_id", pa.int32()),
            pa.field("table_name_code", pa.string()),
            pa.field("table_name_c", pa.null()),
            pa.field("abc", pa.null()),
            pa.field("last_col", pa.null()),
        ]
    )


@pytest.fixture()
def code_suffix():
    return pa.schema(
        [
            pa.field("table_name_code", pa.string()),
        ]
    )


@pytest.fixture()
def guid():
    return pa.schema(
        [
            pa.field("col1", pa.string()),
            pa.field("COL2", pa.null()),
            pa.field("table_name_id", pa.int32()),
            pa.field("table_name_code", pa.string()),
            pa.field("table_name_c", pa.null()),
            pa.field("abc", pa.null()),
            pa.field("table_name_guid", pa.null()),
        ]
    )


@pytest.fixture()
def basic_table():
    pylist = [
        {"n_legs": 2, "animals": "Flamingo"},
        {"year": 2021, "animals": "Centipede"},
    ]
    pa.Table.from_pylist(pylist)


def test_basic_schema(pyarrow_schema_id):
    assert helpers.get_keys("table_name", pyarrow_schema_id) == ["table_name_id"]
    assert helpers.get_columns_to_drop(pyarrow_schema_id) == [
        "COL2",
        "table_name_c",
        "abc",
        "last_col",
    ]


def test_code_suffix(code_suffix):
    assert helpers.get_keys("TABLE_NAME", code_suffix) == ["table_name_code"]


def test_guid_suffix(guid):
    assert helpers.get_keys("TABLE_NAME", guid) == ["table_name_guid"]


def test_change_columns(basic_table):
    # NOTE: change tests here if you actually want datasets to change
    assert helpers.transform_for_common(basic_table) == basic_table

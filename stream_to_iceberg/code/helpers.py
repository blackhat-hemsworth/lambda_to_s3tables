import pyarrow as pa
import logging

console = logging.getLogger()
console.setLevel("INFO")


def get_keys(source_name: str, schema: pa.Schema) -> list:
    # NOTE: do whatever natural keys / config logic here
    suffixes = ["GUID", "ID", "CODE"]
    names_lower = [name.lower() for name in schema.names]
    for suffix in suffixes:
        pk_suspect = f"{source_name}_{suffix}".lower()
        if pk_suspect in names_lower:
            console.info(f"using {pk_suspect} as primary key")
            return [pk_suspect]
    raise Exception("no primary or natural keys found")


def get_columns_to_drop(schema: pa.Schema) -> list:
    to_drop = []
    if [any_nulls for any_nulls in schema.types if any_nulls == pa.null()]:
        null_columns = [
            name for (name, t) in zip(schema.names, schema.types) if t == pa.null()
        ]
        to_drop.extend(null_columns)
    # NOTE: add other logic for which columns need to be dropped
    return to_drop


def transform_for_common(b: pa.Table) -> pa.Table:
    # NOTE: any added / re-named columns should go here
    # those changes would also need to be reflected in the schema
    # you could adjust destination_schema before creating table or use pyiceberg schema mgmt API
    return b

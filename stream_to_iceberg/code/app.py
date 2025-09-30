from pyiceberg.catalog import load_catalog
from pyiceberg.exceptions import CommitFailedException
import logging
import boto3
import pyarrow as pa
from pyarrow import csv
import s3fs
from . import helpers

s3 = s3fs.S3FileSystem()
credentials = boto3.Session().get_credentials().get_frozen_credentials()

console = logging.getLogger()
console.setLevel("INFO")

read_opts = csv.ReadOptions(block_size=9_000_000)
catalog = load_catalog(name="glue_catalog")


def lambda_handler(event, context):
    # NOTE: this assumes that your db + table_name will match the source + schema_object names (see events/event.json)
    # if that isn't true, adjust this logic :=)
    s3_event = event["Records"][0]["s3"]
    filename = s3_event["object"]["key"]
    namespace = filename.rsplit("/")[1]
    source_name = filename.rsplit("/")[3]
    table_name = "_".join(filename.rsplit("/")[2:4])
    full_table_name = f"{namespace}.{table_name}".lower()
    console.info(full_table_name)

    file_handler = s3.open(
        f"{s3_event['bucket']['name']}/{filename}", compression="gzip"
    )
    reader = csv.open_csv(file_handler, read_opts)

    keys = helpers.get_keys(source_name, reader.schema)
    drop_columns = helpers.get_columns_to_drop(reader.schema)
    destination_schema = reader.schema
    for column in drop_columns:
        destination_schema = destination_schema.remove(
            destination_schema.get_field_index(column)
        )

    if catalog.table_exists(full_table_name):
        console.info(f"loading {full_table_name}")
        tbl = catalog.load_table(full_table_name)
    else:
        console.info(f"{full_table_name} not found, creating table")
        tbl = catalog.create_table(full_table_name, pa.schema(destination_schema))

    console.info("upserting new rows")
    n_rows = 0

    for batch in reader:
        batch_tbl = (
            pa.Table.from_batches([batch])
            .drop(drop_columns)
            .rename_columns([name.lower() for name in destination_schema.names])
        )
        batch_tbl = helpers.transform_for_common(batch_tbl)

        for upsert_attempt in range(10):
            try:
                tbl.upsert(batch_tbl, keys)
                n_rows += batch_tbl.num_rows
                console.info(f"upserted {n_rows} rows")
                break

            except CommitFailedException as e:
                # iceberg concurrency exception
                console.warning(e)
                continue

    return {"rows_upserted": n_rows}

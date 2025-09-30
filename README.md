# AWS SAM Template to Stream S3 Events to Iceberg S3 Tables

## Using Lambda and PyIceberg

### Source: S3 Events

In this particular case the SAM will be triggered by DMS loads to S3, but this same template could be used for anything that puts moderately sized files to an S3 bucket.

### Process: Lambda (app.py) + PyIceberg

To process the files, we use the workflow in app.py to read batches into the S3 Tables. The .pyiceberg.yaml file has options for both REST and Glue endpoints, but we have configured the lambda to use the Glue one per [AWS guidance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables-integrating-open-source.html). Please see the NOTEs for some of the idiosyncracies and access-related tasks that are needed to get the LakeFormation piece of S3Tables federated access working.

### Transform: Lambda (helpers.py)

We also have a few helper functions that clean up rough edges between pyarrow and Iceberg (null columns, for < v3 implementations).

### Access: SAM Template

Configuring access has been by far the hardest part of using S3 Tables so far, so we made sure to include the role *for* this function *in* this template **and** to make notes of the level of access needed in LakeFormation for various actions.

### Dependencies

We tried to keep these as minimal as possible:

- pyiceberg for managing Iceberg upserts

- pyarrow for managing python data representation (necessary for pyiceberg)

- s3fs for getting data into python

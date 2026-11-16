from airflow.providers.snowflake.hooks.snowflake import SnowflakeHook


def load_to_snowflake(
    table: str, stage: str, file_name: str, snowflake_conn_id: str
) -> None:
    """Copy a parquet file into a snowflake table."""

    copy_sql = f"""
        COPY INTO {table}
        FROM @{stage}
        FILES = ('{file_name}')
        FILE_FORMAT = (TYPE = PARQUET)
        MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE        
        INCLUDE_METADATA = (source_file = METADATA$FILENAME)
        FORCE = TRUE
        ON_ERROR = ABORT_STATEMENT;
    """

    try:
        hook = SnowflakeHook(snowflake_conn_id=snowflake_conn_id)
        hook.run(copy_sql, autocommit=False)
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f'Failed to copy "{file_name}" into {table}:\n {e}')
    return file_name

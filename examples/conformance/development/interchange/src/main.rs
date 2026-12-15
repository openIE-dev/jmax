use arrow_array::RecordBatch;
use arrow_ipc::{reader::FileReader, writer::FileWriter};
use parquet::arrow::{ArrowWriter, arrow_reader::ParquetRecordBatchReaderBuilder};
use std::{error::Error, fs::File};

fn main() -> Result<(), Box<dyn Error>> {
    let arrow: Vec<RecordBatch> =
        FileReader::try_new(File::open("reference/stations.arrow")?, None)?
            .collect::<Result<_, _>>()?;
    assert_eq!(arrow.len(), 1);
    let builder =
        ParquetRecordBatchReaderBuilder::try_new(File::open("reference/stations.parquet")?)?;
    // The reader retains file-level metadata on its schema, but individual
    // record batches can omit it. Reattach the source schema before writing IPC.
    let schema = builder.schema().clone();
    assert_eq!(schema, arrow[0].schema());
    let parquet: Vec<RecordBatch> = builder
        .build()?
        .map(|batch| RecordBatch::try_new(schema.clone(), batch?.columns().to_vec()))
        .collect::<Result<_, _>>()?;
    assert_eq!(arrow[0].num_rows(), 6);
    assert_eq!(arrow, parquet);
    std::fs::create_dir_all("probe")?;
    let mut writer =
        FileWriter::try_new(File::create("probe/stations.arrow")?, &parquet[0].schema())?;
    writer.write(&parquet[0])?;
    writer.finish()?;
    let mut writer = ArrowWriter::try_new(
        File::create("probe/stations.parquet")?,
        arrow[0].schema(),
        None,
    )?;
    writer.write(&arrow[0])?;
    writer.close()?;
    println!("PASS Rust retained the PyArrow schema and values");
    Ok(())
}

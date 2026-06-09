# Pipeline Analisis Sentimen Data Media Sosial Real-Time dengan Hadoop Ecosystem

Project ini mengimplementasikan pipeline Big Data untuk pemrosesan, analisis, dan penyimpanan data sentimen media sosial berskala besar menggunakan ekosistem Apache Hadoop yang dijalankan di dalam lingkungan Docker.

---

## 🏗️ Arsitektur Sistem

Pipeline data berjalan dengan aliran sebagai berikut:

1. **Penyimpanan Data (HDFS)**: File mentah CSV diunggah ke Hadoop Distributed File System.
2. **Pemrosesan & Analisis (Apache Hive)**: Data diurai menggunakan `OpenCSVSerde` untuk menangani karakter kutip, lalu diagregasi menggunakan query MapReduce/Window Functions.
3. **Penyimpanan NoSQL (Apache HBase)**: Hasil agregasi dari Hive diekspor menggunakan skrip Python (`HappyBase`) ke HBase untuk kebutuhan *fast lookup*.
4. **Pelaporan (CSV Export)**: Data diekspor dari Hive langsung ke mesin host menjadi file CSV bersih untuk kebutuhan visualisasi.

---

## 🛠️ Tech Stack

* **Infrastruktur**: Docker, Docker Compose
* **Storage Layer**: Hadoop HDFS (NameNode & DataNode)
* **Query Layer**: Apache Hive (HiveServer2, Metastore dengan PostgreSQL backend)
* **NoSQL Database**: Apache HBase (Standalone / RegionServer)
* **Integration**: Python 3.10, HappyBase, Thrift
![Architecture](architecture_bigdata.png)

---

## 📊 Dataset

Project ini menggunakan dataset **Sentiment140** yang berisi 1.6 juta tweet yang telah diberi label sentimen (0 = negatif, 2 = netral, 4 = positif).

* **Sumber Dataset**: [Kaggle - Sentiment140](https://www.kaggle.com/datasets/kazanova/sentiment140)

---

## 🚀 Langkah Penyebaran Pipeline

### 1. Memasukkan Data ke HDFS

Salin dataset dari mesin lokal ke kontainer NameNode, lalu unggah ke HDFS:

```powershell
docker cp tweets_raw.csv namenode:/tmp/
docker exec namenode hdfs dfs -put /tmp/tweets_raw.csv /user/hive/data/

```

### 2. Inisialisasi Database & Skema Hive

Masuk ke Beeline CLI:

```powershell
docker exec -it hive-server beeline -u jdbc:hive2://127.0.0.1:10000 -n hive -p hive

```

Jalankan pembuatan tabel eksternal menggunakan `OpenCSVSerde`:

```sql
CREATE DATABASE IF NOT EXISTS sentiment_db;
USE sentiment_db;

CREATE EXTERNAL TABLE tweets (
    sentiment STRING,
    id STRING,
    `date` STRING,
    flag STRING,
    `user` STRING,
    text STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES (
   "separatorChar" = ",",
   "quoteChar"     = "\""
)
LOCATION '/user/hive/data/'
TBLPROPERTIES ("skip.header.line.count"="1");

```

### 3. Menjalankan Analisis Sentimen (Hive)

Eksekusi query analitik untuk menghasilkan tabel agregasi:

* **Distribusi Sentimen**: Menggunakan Window Function `OVER()`.
* **Tren Kata Kunci**: Menggunakan `LATERAL VIEW EXPLODE(SPLIT())`.
* **Tren Sentimen Harian**: Menggunakan `SUBSTR()`.
* **Ringkasan Pengguna**: Menggunakan `GROUP BY` dengan filter `HAVING COUNT(*) > 5`.

### 4. Ekspor Data ke HBase

Pastikan Thrift Server 1 berjalan di dalam kontainer HBase:

```powershell
docker exec -it hbase-standalone pkill -f thrift
docker exec -d hbase-standalone hbase thrift start -p 9090

```

Jalankan skrip Python untuk memindahkan data hasil analisis dari Hive ke HBase:

```powershell
pip install happybase thriftpy2
python export_to_hbase.py

```

### 5. Ekspor Laporan ke CSV Lokal

Jalankan perintah pengalihan output dari Beeline langsung ke Windows Host:

```powershell
docker exec -i hive-server beeline -u jdbc:hive2://127.0.0.1:10000 --outputformat=csv2 -e "SELECT * FROM sentiment_db.sentiment_distribution;" > sentiment_distribution.csv

```

---

## 📈 Monitoring Dashboard

Status klaster dapat dipantau secara visual melalui Web UI bawaan komponen:

* **Hadoop NameNode**: `http://localhost:9870`
* **HBase Master**: `http://localhost:16010`
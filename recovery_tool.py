import sqlite3
import os
import time
import sys
from datetime import datetime

# ======================== CONFIGURATION ========================
DB_PATH = r"C:\Users\Berke K\Downloads\database_storage (2).db\database_storage (2).db"
OUTPUT_DB = "database_storage_FIXED.db"
LOG_FILE = f"recovery_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

# Recovery Options (Toggle these features)
ENABLE_INTEGRITY_CHECK = True      # Check source DB integrity before recovery
ENABLE_INDEX_RECOVERY = True       # Recover indexes
ENABLE_TRIGGER_RECOVERY = True     # Recover triggers
ENABLE_VIEW_RECOVERY = True        # Recover views
ENABLE_VACUUM = True               # Optimize final DB with VACUUM
ENABLE_BACKUP = True               # Backup existing output DB
BATCH_SIZE = 5000                  # Rows per batch insert
# ================================================================

class Logger:
    def __init__(self, log_file):
        self.log_file = log_file
        self.start_time = time.time()
    
    def log(self, msg, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_msg = f"[{timestamp}] {level}: {msg}"
        print(full_msg)
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(full_msg + "\n")

def mb(path):
    """Calculate file size in MB"""
    return round(os.path.getsize(path) / (1024 * 1024), 2)

def copy_with_retry(src_cursor, dst_cursor, table_name, cols, batch_size=1000):
    """Batch copy with individual retry for failed rows"""
    placeholders = ",".join("?" for _ in cols)
    insert_sql = f"INSERT INTO {table_name} ({','.join(cols)}) VALUES ({placeholders})"
    
    success_count = 0
    error_count = 0
    batch = []
    
    try:
        rows = src_cursor.execute(f"SELECT * FROM {table_name}")
        
        for row in rows:
            batch.append(tuple(row))
            
            if len(batch) >= batch_size:
                try:
                    dst_cursor.executemany(insert_sql, batch)
                    success_count += len(batch)
                    batch = []
                except:
                    # Batch failed: retry individually
                    for single_row in batch:
                        try:
                            dst_cursor.execute(insert_sql, single_row)
                            success_count += 1
                        except:
                            error_count += 1
                    batch = []
        
        # Process remaining batch
        if batch:
            try:
                dst_cursor.executemany(insert_sql, batch)
                success_count += len(batch)
            except:
                for single_row in batch:
                    try:
                        dst_cursor.execute(insert_sql, single_row)
                        success_count += 1
                    except:
                        error_count += 1
        
        return success_count, error_count
    
    except Exception as e:
        return success_count, error_count

def main():
    logger = Logger(LOG_FILE)
    
    logger.log("🩺 Advanced SQLite Recovery Tool v2.0", "START")
    logger.log("=" * 60)
    
    # Check source DB exists
    if not os.path.exists(DB_PATH):
        logger.log("Source database not found!", "ERROR")
        sys.exit(1)
    
    logger.log(f"📦 Source: {DB_PATH} ({mb(DB_PATH)} MB)")
    
    # Backup existing output if enabled
    if ENABLE_BACKUP and os.path.exists(OUTPUT_DB):
        backup = f"{OUTPUT_DB}.backup_{int(time.time())}"
        os.rename(OUTPUT_DB, backup)
        logger.log(f"⚠️ Existing DB backed up: {backup}", "WARN")
    
    # Connect to source DB (read-only)
    try:
        src = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        src.row_factory = sqlite3.Row
        s = src.cursor()
        logger.log("✅ Source DB connected")
    except Exception as e:
        logger.log(f"Failed to open source DB: {e}", "ERROR")
        sys.exit(1)
    
    # Create destination DB
    dst = sqlite3.connect(OUTPUT_DB)
    d = dst.cursor()
    
    # Optimize destination DB
    d.execute("PRAGMA journal_mode=WAL;")
    d.execute("PRAGMA synchronous=NORMAL;")
    d.execute("PRAGMA cache_size=10000;")
    d.execute("PRAGMA temp_store=MEMORY;")
    d.execute("PRAGMA mmap_size=30000000000;")
    logger.log("⚙️ Destination DB optimized (WAL mode, cache boost)")
    
    # Integrity check if enabled
    if ENABLE_INTEGRITY_CHECK:
        logger.log("\n🔍 Running integrity check on source DB...")
        try:
            integrity = s.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity == "ok":
                logger.log("✅ Source DB integrity: OK")
            else:
                logger.log(f"⚠️ Integrity issues found: {integrity}", "WARN")
        except Exception as e:
            logger.log(f"⚠️ Integrity check failed: {e}", "WARN")
    
    # Get all tables
    tables = s.execute("""
        SELECT name, sql FROM sqlite_master
        WHERE type='table' AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """).fetchall()
    
    logger.log(f"\n📋 Found {len(tables)} tables\n")
    
    stats = {
        'total_tables': len(tables),
        'success_tables': 0,
        'failed_tables': 0,
        'total_rows': 0,
        'error_rows': 0,
        'skipped_tables': []
    }
    
    # Process each table
    for idx, t in enumerate(tables, 1):
        name = t["name"]
        sql = t["sql"]
        
        logger.log(f"\n[{idx}/{len(tables)}] 🧪 Table: {name}")
        
        # Create table schema
        try:
            d.execute(sql)
            logger.log(f"  ✅ Schema created")
        except Exception as e:
            logger.log(f"  ❌ CREATE failed: {e}", "ERROR")
            stats['failed_tables'] += 1
            stats['skipped_tables'].append(name)
            continue
        
        # Get row count
        try:
            count = s.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            logger.log(f"  📊 Source: {count:,} rows")
        except:
            count = "?"
        
        # Get column info
        try:
            rows = s.execute(f"SELECT * FROM {name} LIMIT 0")
            cols = [desc[0] for desc in rows.description]
            logger.log(f"  📝 {len(cols)} columns")
        except Exception as e:
            logger.log(f"  ❌ SELECT failed: {e}", "ERROR")
            stats['failed_tables'] += 1
            stats['skipped_tables'].append(name)
            continue
        
        # Copy data with retry
        try:
            success, errors = copy_with_retry(s, d, name, cols, batch_size=BATCH_SIZE)
            dst.commit()
            
            stats['total_rows'] += success
            stats['error_rows'] += errors
            stats['success_tables'] += 1
            
            if errors > 0:
                logger.log(f"  ⚠️ {success:,} successful, {errors:,} failed rows", "WARN")
            else:
                logger.log(f"  ✅ {success:,} rows copied")
                
        except Exception as e:
            logger.log(f"  ❌ Data copy failed: {e}", "ERROR")
            stats['failed_tables'] += 1
            stats['skipped_tables'].append(name)
    
    # Recover indexes if enabled
    if ENABLE_INDEX_RECOVERY:
        logger.log("\n🔧 Recovering indexes...")
        indexes = s.execute("""
            SELECT name, sql FROM sqlite_master
            WHERE type='index' AND name NOT LIKE 'sqlite_%'
            AND sql IS NOT NULL
        """).fetchall()
        
        recovered_indexes = 0
        for idx in indexes:
            try:
                d.execute(idx["sql"])
                recovered_indexes += 1
            except Exception as e:
                logger.log(f"  ⚠️ Index '{idx['name']}' failed: {e}", "WARN")
        
        logger.log(f"✅ Recovered {recovered_indexes}/{len(indexes)} indexes")
    else:
        logger.log("\n⏭️ Index recovery disabled")
        recovered_indexes = 0
        indexes = []
    
    # Recover triggers if enabled
    if ENABLE_TRIGGER_RECOVERY:
        logger.log("\n🎯 Recovering triggers...")
        triggers = s.execute("""
            SELECT name, sql FROM sqlite_master
            WHERE type='trigger'
        """).fetchall()
        
        recovered_triggers = 0
        for trg in triggers:
            try:
                d.execute(trg["sql"])
                recovered_triggers += 1
            except Exception as e:
                logger.log(f"  ⚠️ Trigger '{trg['name']}' failed: {e}", "WARN")
        
        logger.log(f"✅ Recovered {recovered_triggers}/{len(triggers)} triggers")
    else:
        logger.log("\n⏭️ Trigger recovery disabled")
        recovered_triggers = 0
        triggers = []
    
    # Recover views if enabled
    if ENABLE_VIEW_RECOVERY:
        logger.log("\n👁️ Recovering views...")
        views = s.execute("""
            SELECT name, sql FROM sqlite_master
            WHERE type='view'
        """).fetchall()
        
        recovered_views = 0
        for view in views:
            try:
                d.execute(view["sql"])
                recovered_views += 1
            except Exception as e:
                logger.log(f"  ⚠️ View '{view['name']}' failed: {e}", "WARN")
        
        logger.log(f"✅ Recovered {recovered_views}/{len(views)} views")
    else:
        logger.log("\n⏭️ View recovery disabled")
        recovered_views = 0
        views = []
    
    # VACUUM if enabled
    if ENABLE_VACUUM:
        logger.log("\n📦 Running VACUUM + ANALYZE...")
        dst.commit()
        d.execute("VACUUM;")
        d.execute("ANALYZE;")
        dst.commit()
    else:
        logger.log("\n⏭️ VACUUM disabled")
        dst.commit()
    
    # Close connections
    src.close()
    dst.close()
    
    # Final integrity check
    logger.log("\n🔍 Verifying destination DB...")
    final_db = sqlite3.connect(OUTPUT_DB)
    final_cursor = final_db.cursor()
    final_integrity = final_cursor.execute("PRAGMA integrity_check").fetchone()[0]
    final_db.close()
    
    if final_integrity == "ok":
        logger.log("✅ Destination DB integrity: OK")
    else:
        logger.log(f"⚠️ Destination DB integrity: {final_integrity}", "WARN")
    
    # Summary
    elapsed = time.time() - logger.start_time
    logger.log("\n" + "=" * 60)
    logger.log("📊 RECOVERY SUMMARY", "SUMMARY")
    logger.log("=" * 60)
    logger.log(f"📁 Output DB: {OUTPUT_DB}")
    logger.log(f"📦 Size: {mb(DB_PATH)} MB → {mb(OUTPUT_DB)} MB")
    logger.log(f"⏱️ Duration: {elapsed:.1f} seconds")
    logger.log(f"")
    logger.log(f"📋 Total tables: {stats['total_tables']}")
    logger.log(f"✅ Successful: {stats['success_tables']}")
    logger.log(f"❌ Failed: {stats['failed_tables']}")
    logger.log(f"")
    logger.log(f"📊 Total rows: {stats['total_rows']:,}")
    logger.log(f"⚠️ Error rows: {stats['error_rows']:,}")
    logger.log(f"")
    if ENABLE_INDEX_RECOVERY:
        logger.log(f"🔧 Indexes: {recovered_indexes}/{len(indexes)}")
    if ENABLE_TRIGGER_RECOVERY:
        logger.log(f"🎯 Triggers: {recovered_triggers}/{len(triggers)}")
    if ENABLE_VIEW_RECOVERY:
        logger.log(f"👁️ Views: {recovered_views}/{len(views)}")
    
    if stats['skipped_tables']:
        logger.log(f"\n⚠️ Skipped tables: {', '.join(stats['skipped_tables'])}", "WARN")
    
    logger.log(f"\n📄 Detailed log: {LOG_FILE}")
    logger.log("=" * 60)
    logger.log("✅ RECOVERY COMPLETED", "END")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        sys.exit(1)

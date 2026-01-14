# SQL Recovery Tool Advanced

Advanced SQLite database recovery tool with configurable features for corrupted or damaged databases.

## Features

- **Batch Recovery** - Efficient bulk data transfer with individual retry for failed rows
- **Integrity Checking** - Verify source and destination database health
- **Schema Recovery** - Recreate tables, indexes, triggers, and views
- **Configurable Options** - Toggle features on/off based on your needs
- **Detailed Logging** - Track recovery process with timestamped logs
- **Optimization** - WAL mode, cache boost, and VACUUM support

## Configuration

Edit these options at the top of the script:

```python
ENABLE_INTEGRITY_CHECK = True      # Check source DB integrity
ENABLE_INDEX_RECOVERY = True       # Recover indexes
ENABLE_TRIGGER_RECOVERY = True     # Recover triggers
ENABLE_VIEW_RECOVERY = True        # Recover views
ENABLE_VACUUM = True               # Optimize final DB
ENABLE_BACKUP = True               # Backup existing output
BATCH_SIZE = 5000                  # Rows per batch insert
```

## Usage

1. Update `DB_PATH` with your database location
2. Configure recovery options
3. Run the script:

```bash
python recovery_tool.py
```

## Output

- `database_storage_FIXED.db` - Recovered database
- `recovery_log_YYYYMMDD_HHMMSS.txt` - Detailed recovery log

## Technical Details

This tool uses:
- Read-only connection to source database (prevents further corruption)
- WAL (Write-Ahead Logging) mode for better performance
- Batch inserts with fallback to individual row processing
- Memory-optimized pragma settings for large databases

## Disclaimer

**EDUCATIONAL PURPOSE ONLY**

This tool is provided for educational and learning purposes. The code has been refined from AI-generated output with manual corrections and improvements.

**Important:**
- Always backup your databases before attempting recovery
- Test on a copy of your database first
- No warranty or guarantee of data recovery
- Use at your own risk
- Not intended for production use without proper testing
- Author is not responsible for any data loss or corruption

## Requirements

- Python 3.6+
- sqlite3 (built-in)

## License

MIT License - Use freely with proper attribution

---

**Note:** This is a learning project. For critical production databases, consider professional database recovery services.

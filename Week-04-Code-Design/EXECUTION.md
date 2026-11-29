PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> python -m venv .venv
PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> .venv\Scripts\activate
(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> pip install -e ".[dev]"
Obtaining file:///C:/Users/Admin/Downloads/celebal-cle-data-engineering%20%281%29/week4-code-design
  Installing build dependencies ... done
  Checking if build backend supports build_editable ... done
  Getting requirements to build editable ... done
  Preparing editable metadata (pyproject.toml) ... done
Collecting pandas (from nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for pandas from https://files.pythonhosted.org/packages/c8/35/54c22df9e6bdb0fa001da2b8855f997addafd9575f14f25c166a8ef96b6e/pandas-3.1.1-cp312-cp312-win_amd64.whl.metadata
  Downloading pandas-3.1.1-cp312-cp312-win_amd64.whl.metadata (16 kB)
Collecting pyarrow (from nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for pyarrow from https://files.pythonhosted.org/packages/30/61/d94decccacb4dd40a4ebeed0ff3b2cea8f0b680f50184ea7eb0264db779b/pyarrow-26.0.1-cp312-cp312-win_amd64.whl.metadata
  Downloading pyarrow-26.0.1-cp312-cp312-win_amd64.whl.metadata (3.0 kB)
Collecting python-dotenv (from nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for python-dotenv from https://files.pythonhosted.org/packages/60/d1/38f3a3405989a89ac18390803e70c6ad7c7760da4f9b83cbeca0c44a0c72/python_dotenv-1.2.4-py3-none-any.whl.metadata
  Downloading python_dotenv-1.2.4-py3-none-any.whl.metadata (29 kB)
Collecting pytest (from nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for pytest from https://files.pythonhosted.org/packages/51/39/1f5d8c8877a0fa327db959c19341d4be61660de1ab6b7391f9eb805bcd67/pytest-9.2.0-py3-none-any.whl.metadata
  Downloading pytest-9.2.0-py3-none-any.whl.metadata (7.9 kB)
Collecting ruff (from nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for ruff from https://files.pythonhosted.org/packages/4b/9d/18ba9730addfc7554c70d6f171fb8dc2c08e774d9fb2b98e7946ef845c59/ruff-0.17.6-py3-none-win_amd64.whl.metadata
  Downloading ruff-0.17.6-py3-none-win_amd64.whl.metadata (21 kB)
Collecting numpy>=2.0.2 (from pandas->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for numpy>=2.0.2 from https://files.pythonhosted.org/packages/d1/71/b1ce51834c21020d189332979d38ba7350eb6cd7ca8c8ec424a663b0ca6f/numpy-2.5.5-cp312-cp312-win_amd64.whl.metadata
  Downloading numpy-2.5.5-cp312-cp312-win_amd64.whl.metadata (6.6 kB)
Collecting python-dateutil>=2.9.0 (from pandas->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for python-dateutil>=2.9.0 from https://files.pythonhosted.org/packages/2f/a9/52b89563d154433d79b51ed1eb4842bf7334cb2696891a7fe135618853d7/python_dateutil-4.0.0-py3-none-any.whl.metadata
  Downloading python_dateutil-4.0.0-py3-none-any.whl.metadata (7.3 kB)
Collecting tzdata (from pandas->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for tzdata from https://files.pythonhosted.org/packages/0a/66/9a06c2227fedfd4919f0eaaa8b94377d9730882a7e4f95823c9a331ab5e1/tzdata-2026.6-py2.py3-none-any.whl.metadata
  Downloading tzdata-2026.6-py2.py3-none-any.whl.metadata (1.4 kB)
Collecting colorama>=0.4 (from pytest->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for colorama>=0.4 from https://files.pythonhosted.org/packages/d1/d6/3965ed04c63042e047cb6a3e6ed1a63a35087b6a609aa3a15ed8ac56c221/colorama-0.4.6-py2.py3-none-any.whl.metadata
  Downloading colorama-0.4.6-py2.py3-none-any.whl.metadata (17 kB)
Collecting iniconfig>=2 (from pytest->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for iniconfig>=2 from https://files.pythonhosted.org/packages/56/43/4ca9e49d27a1fcf6bece6f6aec0ea46bb9112489b93d4b688fb415457bdb/iniconfig-2.3.1-py3-none-any.whl.metadata
  Downloading iniconfig-2.3.1-py3-none-any.whl.metadata (2.8 kB)
Collecting packaging>=24 (from pytest->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for packaging>=24 from https://files.pythonhosted.org/packages/ba/7b/5504f91c9c2733f693d7759e50ede5d27119d4da7e5836c46d3b5ff81d56/packaging-26.4-py3-none-any.whl.metadata
  Downloading packaging-26.4-py3-none-any.whl.metadata (3.5 kB)
Collecting pluggy<2,>=1.6 (from pytest->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for pluggy<2,>=1.6 from https://files.pythonhosted.org/packages/40/9e/2b38731e0fc536806f16490e1a12d7f0dc2a1235aa8cc07bcc75416a7daa/pluggy-1.7.0-py3-none-any.whl.metadata
  Downloading pluggy-1.7.0-py3-none-any.whl.metadata (5.0 kB)
Collecting pygments>=2.15 (from pytest->nyc-taxi-pipeline==0.1.0)
  Obtaining dependency information for pygments>=2.15 from https://files.pythonhosted.org/packages/71/46/17f022dd3e953bf20a04a028a21ec746d942f8d2af30fa0f124fa0e6a684/pygments-2.21.0-py3-none-any.whl.metadata
  Downloading pygments-2.21.0-py3-none-any.whl.metadata (2.5 kB)
Downloading pandas-3.1.1-cp312-cp312-win_amd64.whl (10.8 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 10.8/10.8 MB 10.7 MB/s eta 0:00:00
Downloading pyarrow-26.0.1-cp312-cp312-win_amd64.whl (29.1 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 29.1/29.1 MB 5.9 MB/s eta 0:00:00
Downloading pytest-9.2.0-py3-none-any.whl (411 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 411.8/411.8 kB 6.4 MB/s eta 0:00:00
Downloading python_dotenv-1.2.4-py3-none-any.whl (23 kB)
Downloading ruff-0.17.6-py3-none-win_amd64.whl (10.4 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 10.4/10.4 MB 5.5 MB/s eta 0:00:00
Downloading colorama-0.4.6-py2.py3-none-any.whl (25 kB)
Downloading iniconfig-2.3.1-py3-none-any.whl (7.6 kB)
Downloading numpy-2.5.5-cp312-cp312-win_amd64.whl (12.6 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 12.6/12.6 MB 4.0 MB/s eta 0:00:00
Downloading packaging-26.4-py3-none-any.whl (140 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 140.0/140.0 kB 8.1 MB/s eta 0:00:00
Downloading pluggy-1.7.0-py3-none-any.whl (27 kB)
Downloading pygments-2.21.0-py3-none-any.whl (1.3 MB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 1.3/1.3 MB 5.0 MB/s eta 0:00:00
Downloading python_dateutil-4.0.0-py3-none-any.whl (92 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 92.9/92.9 kB 5.2 MB/s eta 0:00:00
Downloading tzdata-2026.6-py2.py3-none-any.whl (348 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 348.2/348.2 kB 5.5 MB/s eta 0:00:00
Building wheels for collected packages: nyc-taxi-pipeline
  Building editable for nyc-taxi-pipeline (pyproject.toml) ... done
  Created wheel for nyc-taxi-pipeline: filename=nyc_taxi_pipeline-0.1.0-0.editable-py3-none-any.whl size=1473 sha256=36d89c822fe0d5c02c8e5177217302f0f11659096c065f447aab81217f522ba2
  Stored in directory: C:\Users\Admin\AppData\Local\Temp\pip-ephem-wheel-cache-nx7wyjaf\wheels\cf\07\c3\cde606da7f88e09fa6a0958ec73edc87a5da68da1c12cd1529
Successfully built nyc-taxi-pipeline
Installing collected packages: tzdata, ruff, python-dotenv, pygments, pyarrow, pluggy, packaging, numpy, iniconfig, colorama, python-dateutil, pytest, pandas, nyc-taxi-pipeline
Successfully installed colorama-0.4.6 iniconfig-2.3.1 numpy-2.5.5 nyc-taxi-pipeline-0.1.0 packaging-26.4 pandas-3.1.1 pluggy-1.7.0 pyarrow-26.0.1 pygments-2.21.0 pytest-9.2.0 python-dateutil-4.0.0 python-dotenv-1.2.4 ruff-0.17.6 tzdata-2026.6

[notice] A new release of pip is available: 23.2.1 -> 26.3
[notice] To update, run: python.exe -m pip install --upgrade pip


=====================================       PYTEST EXECUTION      ============================================================================


(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> python -m pytest -v
======================================================================= test session starts =======================================================================
platform win32 -- Python 3.12.1, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design
configfile: pyproject.toml
testpaths: tests
collected 7 items                                                                                                                                                  

tests/test_aggregates.py::test_daily_summary_counts_and_revenue PASSED                                                                                       [ 14%]
tests/test_aggregates.py::test_top_pickup_zones_is_sorted_busiest_first PASSED                                                                               [ 28%]
tests/test_cleaning.py::test_clean_trips_removes_invalid_rows PASSED                                                                                         [ 42%]
tests/test_cleaning.py::test_clean_trips_drops_duplicates PASSED                                                                                             [ 57%]
tests/test_config.py::test_settings_defaults PASSED                                                                                                          [ 71%]
tests/test_config.py::test_settings_read_environment_variables PASSED                                                                                        [ 85%]
tests/test_transforms.py::test_add_derived_columns PASSED                                                                                                    [100%]

======================================================================== 7 passed in 0.19s ========================================================================

=====================================       RUFF EXECUTION      ============================================================================

(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> ruff check .
All checks passed!
(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> ruff format .
15 files left unchanged
(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> $env:NYC_ROW_LIMIT_PER_FILE="200000"
(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> python -m nyc_taxi.pipeline
2026-11-29 13:53:42,284 | INFO     | nyc_taxi.ingest | Found 0 input file(s) in data
2026-11-29 13:53:42,284 | ERROR    | __main__ | Pipeline failed: No files matching yellow_tripdata_*.parquet in data
(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> $env:NYC_MAX_DISTANCE="50"
(.venv) PS C:\Users\Admin\Downloads\celebal-cle-data-engineering (1)\week4-code-design> python -m nyc_taxi.pipeline
2026-11-29 13:54:09,405 | INFO     | nyc_taxi.ingest | Found 0 input file(s) in data
2026-11-29 13:54:09,405 | ERROR    | __main__ | Pipeline failed: No files matching yellow_tripdata_*.parquet in data
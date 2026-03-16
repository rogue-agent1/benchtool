# benchtool
Command benchmarking with statistics and comparison mode.
```bash
python benchtool.py "ls -la" -n 20
python benchtool.py --compare "python3 -c 'pass'" "node -e ''" -n 10
python benchtool.py "sleep 0.1" -n 5 --json
```
## Zero dependencies. Python 3.6+.

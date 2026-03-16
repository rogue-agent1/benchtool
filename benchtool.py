#!/usr/bin/env python3
"""benchtool - Command benchmarking tool."""
import subprocess, argparse, time, sys, statistics, json

def run_once(cmd, shell=True):
    start = time.perf_counter()
    r = subprocess.run(cmd, shell=shell, capture_output=True)
    elapsed = time.perf_counter() - start
    return {'time': elapsed, 'exit': r.returncode, 'stdout_len': len(r.stdout), 'stderr_len': len(r.stderr)}

def main():
    p = argparse.ArgumentParser(description='Command benchmarking')
    p.add_argument('command', nargs='+', help='Command(s) to benchmark')
    p.add_argument('-n', '--runs', type=int, default=10)
    p.add_argument('-w', '--warmup', type=int, default=1)
    p.add_argument('--compare', action='store_true', help='Compare multiple commands')
    p.add_argument('-j', '--json', action='store_true')
    args = p.parse_args()

    if args.compare:
        commands = args.command
    else:
        commands = [' '.join(args.command)]

    results = {}
    for cmd in commands:
        # Warmup
        for _ in range(args.warmup):
            run_once(cmd)
        
        times = []
        sys.stderr.write(f"Benchmarking: {cmd}\n")
        for i in range(args.runs):
            r = run_once(cmd)
            times.append(r['time'])
            sys.stderr.write(f"  Run {i+1}/{args.runs}: {r['time']*1000:.1f}ms\n")
        
        results[cmd] = {
            'mean': statistics.mean(times),
            'median': statistics.median(times),
            'min': min(times),
            'max': max(times),
            'stdev': statistics.stdev(times) if len(times) > 1 else 0,
            'runs': args.runs,
            'times': times,
        }

    if args.json:
        print(json.dumps(results, indent=2))
        return

    print(f"\n{'Command':<40} {'Mean':>10} {'Median':>10} {'Min':>10} {'Max':>10} {'Stdev':>10}")
    print('-' * 92)
    
    fastest = min(results.values(), key=lambda r: r['mean'])
    for cmd, r in results.items():
        ratio = f" ({r['mean']/fastest['mean']:.2f}x)" if r['mean'] != fastest['mean'] else " (fastest)"
        print(f"{cmd[:39]:<40} {r['mean']*1000:>8.1f}ms {r['median']*1000:>8.1f}ms {r['min']*1000:>8.1f}ms {r['max']*1000:>8.1f}ms {r['stdev']*1000:>8.1f}ms{ratio}")

if __name__ == '__main__':
    main()

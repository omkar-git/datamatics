# run_etl.py
import subprocess, sys, time

scripts = [
    ('generate data', 'generate_data.py'),
    ('create schema', 'setup_schema.py'),
    ('load dimensions', 'load_dimensions.py'),
    ('load facts', 'load_facts.py'),
    ('analytics', 'analytics.py')
]

def run(cmd):
    print(f"--- running: {cmd} ---")
    r = subprocess.run([sys.executable, cmd], capture_output=True, text=True)
    print(r.stdout)
    if r.returncode != 0:
        print("ERROR:", r.stderr)
        raise SystemExit(1)

if __name__ == '__main__':
    for name, script in scripts:
        run(script)
        time.sleep(0.5)
    print("ETL pipeline complete.")

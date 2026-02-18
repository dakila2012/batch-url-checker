import argparse
import sys
import requests
from urllib.parse import urlparse

def is_valid_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme in ('http', 'https'), result.netloc])
    except:
        return False

def check_url(url, timeout):
    if not is_valid_url(url):
        return None, 0, False, "Invalid URL"
    try:
        resp = requests.get(url, timeout=timeout, allow_redirects=True)
        return resp.status_code, resp.elapsed.total_seconds(), True, None
    except requests.exceptions.RequestException as e:
        return None, 0, False, str(e)
    except Exception as e:
        return None, 0, False, str(e)

def main():
    parser = argparse.ArgumentParser(description="Batch URL checker: Check HTTP status of multiple URLs from a file or stdin.")
    parser.add_argument('input_file', nargs='?', default=None, help="Input file with one URL per line (omit or use '-' for stdin)")
    parser.add_argument('--output', '-o', help="Output file (default: stdout)")
    parser.add_argument('--timeout', type=float, default=10.0, help="Request timeout in seconds (default: 10.0)")
    args = parser.parse_args()

    input_file = args.input_file
    use_stdin = input_file is None or input_file == '-'
    if use_stdin:
        if sys.stdin.isatty():
            print("No URLs to check.", file=sys.stderr)
            sys.exit(0)
        urls = [line.strip() for line in sys.stdin if line.strip()]
    else:
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"Error: Input file '{input_file}' not found.", file=sys.stderr)
            sys.exit(1)
        except (OSError, UnicodeDecodeError) as e:
            print(f"Error reading input file '{input_file}': {e}", file=sys.stderr)
            sys.exit(1)

    if not urls:
        print("No URLs to check.", file=sys.stderr)
        sys.exit(0)

    if args.output:
        try:
            out_file = open(args.output, 'w', encoding='utf-8')
        except OSError as e:
            print(f"Error opening output file '{args.output}': {e}", file=sys.stderr)
            sys.exit(1)
    else:
        out_file = sys.stdout
    try:
        print("=" * 100, file=out_file)
        print(f"{'URL':<80} | Status", file=out_file)
        print("=" * 100, file=out_file)

        ok_count = 0
        for url in urls:
            status, elapsed, success, msg = check_url(url, args.timeout)
            if success:
                status_str = f"{status} OK ({elapsed:.2f}s)"
                ok_count += 1
            else:
                status_str = f"ERROR: {msg}"
            print(f"{url:<80} | {status_str}", file=out_file)

        print("=" * 100, file=out_file)
        print(f"Summary: {len(urls)} URLs checked, {ok_count} OK, {len(urls) - ok_count} failed.", file=out_file)
    finally:
        if args.output:
            out_file.close()

if __name__ == "__main__":
    main()

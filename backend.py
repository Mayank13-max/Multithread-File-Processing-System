import threading
import time
import psutil

def split_into_chunks(lines, num_threads):
    total = len(lines)
    chunk_size = max(1, total // num_threads)

    chunks = []
    for i in range(num_threads):
        start = i * chunk_size
        end = start + chunk_size if i < num_threads - 1 else total
        chunks.append(lines[start:end])
    return chunks


def process_chunk(chunk, thread_id, results, lock, log):
    log.append(f'<span class="hi">›</span> Thread-{thread_id} started '
               f'<span class="dim">({len(chunk)} lines)</span>')

    local_words = sum(len(line.split()) for line in chunk)
    local_lines = len(chunk)
    local_chars = sum(len(line) for line in chunk)

    # CRITICAL SECTION
    with lock:
        results["words"] += local_words
        results["lines"] += local_lines
        results["chars"] += local_chars

    log.append(f'<span class="done">✓</span> Thread-{thread_id} done '
               f'<span class="dim">words={local_words} | lines={local_lines} | chars={local_chars}</span>')


def run_processing(lines, num_threads):
    results = {"words": 0, "lines": 0, "chars": 0}
    lock = threading.Lock()
    log = []

    chunks = split_into_chunks(lines, num_threads)
    log.append(f'<span class="dim">── File split into {num_threads} chunk(s) ──</span>')

    threads = []
    start_time = time.time()

    for i, chunk in enumerate(chunks):
        t = threading.Thread(
            target=process_chunk,
            args=(chunk, i + 1, results, lock, log)
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    elapsed = time.time() - start_time
    log.append(f'<span class="dim">── All threads finished ──</span>')

    return results, log, elapsed


def get_system_stats():
    cpu = psutil.cpu_percent(interval=0.3)
    mem = psutil.virtual_memory().percent
    return cpu, mem
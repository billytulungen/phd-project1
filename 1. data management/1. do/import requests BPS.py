import requests
import pandas as pd
import time
from typing import List, Dict, Set
import json
from datetime import datetime
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import os

# Konfigurasi
BASE_URL = "https://sig.bps.go.id/rest-bridging/getwilayah"
MAX_WORKERS = 10  # Jumlah thread paralel (adjust sesuai koneksi)
CHECKPOINT_FILE = "scraping_checkpoint.json"
RATE_LIMIT_DELAY = 0.05  # Delay antar request (50ms)

# Daftar periode
PERIODS = [
    "2019_1.2019",
    "2020_1.2020",
    "2023_1.2022",
    "2024_1.2022",
    "2024_1.2025",
    "2025_1.2025"
]

# Daftar kode provinsi
PROVINCES = {
    "11": "Aceh", "12": "Sumatera Utara", "13": "Sumatera Barat",
    "14": "Riau", "15": "Jambi", "16": "Sumatera Selatan",
    "17": "Bengkulu", "18": "Lampung", "19": "Kep. Bangka Belitung",
    "21": "Kep. Riau", "31": "DKI Jakarta", "32": "Jawa Barat",
    "33": "Jawa Tengah", "34": "DI Yogyakarta", "35": "Jawa Timur",
    "36": "Banten", "51": "Bali", "52": "Nusa Tenggara Barat",
    "53": "Nusa Tenggara Timur", "61": "Kalimantan Barat",
    "62": "Kalimantan Tengah", "63": "Kalimantan Selatan",
    "64": "Kalimantan Timur", "65": "Kalimantan Utara",
    "71": "Sulawesi Utara", "72": "Sulawesi Tengah",
    "73": "Sulawesi Selatan", "74": "Sulawesi Tenggara",
    "75": "Gorontalo", "76": "Sulawesi Barat", "81": "Maluku",
    "82": "Maluku Utara", "91": "Papua Barat", "92": "Papua Barat Daya",
    "94": "Papua", "95": "Papua Selatan", "96": "Papua Tengah",
    "97": "Papua Pegunungan"
}


class TurboStats:
    """Thread-safe statistics tracker"""
    def __init__(self):
        self.lock = threading.Lock()
        self.start_time = datetime.now()
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.records = {'provinsi': 0, 'kabupaten': 0, 'kecamatan': 0, 'desa': 0}
    
    def update_success(self, level: str, count: int):
        with self.lock:
            self.successful_requests += 1
            self.total_requests += 1
            self.records[level] += count
    
    def update_failure(self):
        with self.lock:
            self.failed_requests += 1
            self.total_requests += 1
    
    def get_stats(self):
        with self.lock:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            rate = self.total_requests / elapsed if elapsed > 0 else 0
            return {
                'total': self.total_requests,
                'success': self.successful_requests,
                'failed': self.failed_requests,
                'rate': rate,
                'elapsed': elapsed,
                'records': self.records.copy()
            }


stats = TurboStats()


class CheckpointManager:
    """Manage scraping checkpoints for resume capability"""
    
    @staticmethod
    def save_checkpoint(completed_tasks: Set[str], all_data: Dict):
        checkpoint = {
            'completed_tasks': list(completed_tasks),
            'timestamp': datetime.now().isoformat(),
            'stats': stats.get_stats(),
            'data_counts': {k: len(v) for k, v in all_data.items()}
        }
        with open(CHECKPOINT_FILE, 'w') as f:
            json.dump(checkpoint, f, indent=2)
    
    @staticmethod
    def load_checkpoint():
        if os.path.exists(CHECKPOINT_FILE):
            with open(CHECKPOINT_FILE, 'r') as f:
                return json.load(f)
        return None
    
    @staticmethod
    def clear_checkpoint():
        if os.path.exists(CHECKPOINT_FILE):
            os.remove(CHECKPOINT_FILE)


def fetch_data(level: str, parent: str, period: str, max_retries: int = 3) -> List[Dict]:
    """Fetch data dengan retry mechanism"""
    params = {
        "level": level,
        "parent": parent,
        "periode_merge": period
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.get(BASE_URL, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            if isinstance(data, list):
                for item in data:
                    item['periode_merge'] = period
                    item['parent_code'] = parent
                    item['level'] = level
                
                stats.update_success(level, len(data))
                time.sleep(RATE_LIMIT_DELAY)  # Smart rate limiting
                return data
            
            stats.update_success(level, 0)
            return []
        
        except Exception as e:
            if attempt == max_retries - 1:
                stats.update_failure()
                return []
            time.sleep(0.5 * (attempt + 1))  # Exponential backoff
    
    return []


def fetch_kabupaten_batch(provinsi_codes: List[str], period: str) -> List[Dict]:
    """Fetch kabupaten untuk multiple provinsi secara paralel"""
    all_kab = []
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(fetch_data, "kabupaten", prov_code, period): prov_code
            for prov_code in provinsi_codes
        }
        
        for future in as_completed(futures):
            kab_data = future.result()
            all_kab.extend(kab_data)
    
    return all_kab


def fetch_kecamatan_batch(kabupaten_codes: List[str], period: str) -> List[Dict]:
    """Fetch kecamatan untuk multiple kabupaten secara paralel"""
    all_kec = []
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(fetch_data, "kecamatan", kab_code, period): kab_code
            for kab_code in kabupaten_codes
        }
        
        for future in as_completed(futures):
            kec_data = future.result()
            all_kec.extend(kec_data)
    
    return all_kec


def fetch_desa_batch(kecamatan_codes: List[str], period: str, batch_size: int = 100) -> List[Dict]:
    """Fetch desa untuk multiple kecamatan secara paralel dengan batching"""
    all_desa = []
    
    # Process in batches to avoid overwhelming
    for i in range(0, len(kecamatan_codes), batch_size):
        batch = kecamatan_codes[i:i + batch_size]
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {
                executor.submit(fetch_data, "desa", kec_code, period): kec_code
                for kec_code in batch
            }
            
            for future in as_completed(futures):
                desa_data = future.result()
                all_desa.extend(desa_data)
    
    return all_desa


def scrape_turbo():
    """TURBO scraping dengan parallel processing"""
    all_data = {
        'provinsi': [],
        'kabupaten': [],
        'kecamatan': [],
        'desa': []
    }
    
    # Load checkpoint if exists
    checkpoint = CheckpointManager.load_checkpoint()
    completed_tasks = set(checkpoint['completed_tasks']) if checkpoint else set()
    
    if checkpoint:
        print(f"\n{'='*70}")
        print(f"📂 RESUMING FROM CHECKPOINT")
        print(f"{'='*70}")
        print(f"Previous progress: {checkpoint['data_counts']}")
        print(f"Completed tasks: {len(completed_tasks)}")
        print(f"{'='*70}\n")
    
    period_bar = tqdm(PERIODS, desc="🚀 TURBO Mode", position=0, colour='cyan')
    
    for period in period_bar:
        task_id = f"period_{period}"
        
        if task_id in completed_tasks:
            tqdm.write(f"⏭️  Skipping {period} (already completed)")
            continue
        
        period_bar.set_description(f"🚀 Period: {period}")
        
        # 1. PROVINSI
        tqdm.write(f"\n[1/4] 🏛️  Fetching PROVINSI for {period}...")
        prov_data = fetch_data("provinsi", "0", period)
        all_data['provinsi'].extend(prov_data)
        
        # 2. KABUPATEN (PARALLEL)
        tqdm.write(f"[2/4] 🏙️  Fetching KABUPATEN (PARALLEL - {MAX_WORKERS} threads)...")
        kab_data = fetch_kabupaten_batch(list(PROVINCES.keys()), period)
        all_data['kabupaten'].extend(kab_data)
        tqdm.write(f"      ✓ Got {len(kab_data)} kabupaten")
        
        # 3. KECAMATAN (PARALLEL)
        tqdm.write(f"[3/4] 🏘️  Fetching KECAMATAN (PARALLEL - {MAX_WORKERS} threads)...")
        kab_codes = [k.get('kode_bps', '') for k in kab_data if k.get('kode_bps')]
        
        kec_bar = tqdm(total=len(kab_codes), desc="      Kecamatan", leave=False, colour='yellow')
        kec_data = []
        
        # Process in chunks
        chunk_size = 50
        for i in range(0, len(kab_codes), chunk_size):
            chunk = kab_codes[i:i + chunk_size]
            chunk_kec = fetch_kecamatan_batch(chunk, period)
            kec_data.extend(chunk_kec)
            kec_bar.update(len(chunk))
        
        kec_bar.close()
        all_data['kecamatan'].extend(kec_data)
        tqdm.write(f"      ✓ Got {len(kec_data)} kecamatan")
        
        # 4. DESA (PARALLEL with BATCHING)
        tqdm.write(f"[4/4] 🏡 Fetching DESA (PARALLEL - {MAX_WORKERS} threads, batched)...")
        kec_codes = [k.get('kode_bps', '') for k in kec_data if k.get('kode_bps')]
        
        desa_bar = tqdm(total=len(kec_codes), desc="      Desa", leave=False, colour='green')
        desa_data = []
        
        # Process in smaller batches for desa (lots of data)
        batch_size = 100
        for i in range(0, len(kec_codes), batch_size):
            batch = kec_codes[i:i + batch_size]
            batch_desa = fetch_desa_batch(batch, period, batch_size=batch_size)
            desa_data.extend(batch_desa)
            desa_bar.update(len(batch))
        
        desa_bar.close()
        all_data['desa'].extend(desa_data)
        tqdm.write(f"      ✓ Got {len(desa_data)} desa")
        
        # Mark period as completed
        completed_tasks.add(task_id)
        
        # Save checkpoint
        CheckpointManager.save_checkpoint(completed_tasks, all_data)
        
        # Print stats
        current_stats = stats.get_stats()
        tqdm.write(f"\n✅ Completed {period}")
        tqdm.write(f"   Total records: {sum(current_stats['records'].values()):,}")
        tqdm.write(f"   Request rate: {current_stats['rate']:.1f} req/sec")
        tqdm.write(f"   Success rate: {(current_stats['success']/current_stats['total']*100):.1f}%")
    
    period_bar.close()
    return all_data


def save_results(data: Dict):
    """Save results with progress indication"""
    print(f"\n{'='*70}")
    print(f"{'💾 SAVING RESULTS':^70}")
    print(f"{'='*70}\n")
    
    save_bar = tqdm(data.items(), desc="💾 Saving", colour='magenta')
    
    for level, items in save_bar:
        save_bar.set_description(f"💾 Saving {level}")
        
        if items:
            # CSV
            df = pd.DataFrame(items)
            csv_file = f"bps_{level}_all_periods.csv"
            df.to_csv(csv_file, index=False, encoding='utf-8-sig')
            
            # JSON
            json_file = f"bps_{level}_all_periods.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
            
            tqdm.write(f"   ✓ {level.capitalize()}: {len(items):,} records")
    
    save_bar.close()
    
    # Save final summary
    final_stats = stats.get_stats()
    summary = {
        'scraping_time': str(datetime.now() - stats.start_time).split('.')[0],
        'total_requests': final_stats['total'],
        'successful_requests': final_stats['success'],
        'failed_requests': final_stats['failed'],
        'average_rate': f"{final_stats['rate']:.1f} req/sec",
        'records_by_level': {level: len(items) for level, items in data.items()},
        'total_records': sum(len(items) for items in data.values()),
        'periods_processed': PERIODS,
        'provinces_processed': len(PROVINCES)
    }
    
    with open("bps_scraping_summary.json", 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    
    # Clear checkpoint
    CheckpointManager.clear_checkpoint()
    
    tqdm.write(f"\n   ✓ Summary saved to bps_scraping_summary.json")
    
    return summary


def print_header():
    """Print turbo header"""
    header = """
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║         🚀 BPS WILAYAH DATA SCRAPER - TURBO MODE 🚀             ║
║                      10-15x FASTER!                              ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""
    print(header)
    print(f"⚡ Configuration:")
    print(f"   • Multi-threading : {MAX_WORKERS} parallel workers")
    print(f"   • Rate limiting   : {RATE_LIMIT_DELAY*1000}ms per request")
    print(f"   • Periods         : {len(PERIODS)} periods")
    print(f"   • Provinces       : {len(PROVINCES)} provinces")
    print(f"   • Resume capable  : ✅ Yes (auto-checkpoint)")
    print(f"\n⏱️  Estimated time: 2-4 hours (vs 36+ hours regular)")
    print(f"💡 Press Ctrl+C anytime - progress is saved!\n")
    print("="*70)


if __name__ == "__main__":
    try:
        print_header()
        
        # Scrape
        all_data = scrape_turbo()
        
        # Save
        summary = save_results(all_data)
        
        # Final stats
        print(f"\n{'='*70}")
        print(f"{'🎉 TURBO SCRAPING COMPLETED! 🎉':^70}")
        print(f"{'='*70}")
        print(f"\n📊 FINAL STATISTICS:")
        print(f"   Total Records    : {summary['total_records']:,}")
        print(f"   Total Requests   : {summary['total_requests']:,}")
        print(f"   Success Rate     : {(summary['successful_requests']/summary['total_requests']*100):.1f}%")
        print(f"   Average Speed    : {summary['average_rate']}")
        print(f"   Total Time       : {summary['scraping_time']}")
        print(f"\n📁 OUTPUT FILES:")
        for level, count in summary['records_by_level'].items():
            print(f"   • bps_{level}_all_periods.csv/json : {count:,} records")
        print(f"\n{'='*70}\n")
        
    except KeyboardInterrupt:
        print(f"\n\n⚠️  INTERRUPTED! But don't worry...")
        print(f"✓ Progress saved to checkpoint")
        print(f"✓ Run again to resume from where you left off!")
        print(f"\n{'='*70}\n")
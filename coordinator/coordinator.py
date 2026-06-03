import sys
from pathlib import Path
import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from anonymizer import get_all_strategies, QUASI_IDENTIFIERS
from metrics import calculate_information_loss

NODE_ENDPOINTS = {
    "Node A": "http://127.0.0.1:5001",
    "Node B": "http://127.0.0.1:5002"
}
OUTPUT_DIR = PROJECT_ROOT / "output"
K = 5

def check_global_k_anonymity(strategy: dict):

    global_counts = pd.DataFrame()
    for node_name, base_url in NODE_ENDPOINTS.items():
        try:
            res = requests.post(f"{base_url}/summary-statistics", json=strategy, timeout=3)
            res.raise_for_status()
            node_df = pd.DataFrame(res.json().get("group_counts", []))
            global_counts = pd.concat([global_counts, node_df], ignore_index=True)
        except requests.exceptions.RequestException:
            return False, None

    if not global_counts.empty:
        global_classes = global_counts.groupby(QUASI_IDENTIFIERS)["count"].sum().reset_index()
        failing_groups = global_classes[global_classes["count"] < K]
        return failing_groups.empty, global_classes
    return False, None

def collect_secure_records(chosen_strategy: dict) -> list:
   
    secure_dataset = []
    for node_name, base_url in NODE_ENDPOINTS.items():
        res = requests.post(f"{base_url}/anonymized-records", json=chosen_strategy)
        secure_dataset.extend(res.json().get("records", []))
    return secure_dataset

def main():
    print("=" * 75)
    print("ĐIỀU PHỐI ĐỘ ẨN DANH K PHÂN TÁN (DISTRIBUTED K-ANONYMITY)")
    print("=" * 75)

    for node_name, base_url in NODE_ENDPOINTS.items():
        try: 
            requests.get(f"{base_url}/health", timeout=2)
        except:
            print(f"\n[CẢNH BÁO CRITICAL]: {node_name} HIỆN TẠI KHÔNG HOẠT ĐỘNG.")
            print("Không thể đảm bảo tính ẩn danh k toàn cục trên dữ liệu bị thiếu hụt.")
            print("HỆ THỐNG CHẶN XUẤT FILE (ANONYMIZED OUTPUT IS BLOCKED).")
            print("=" * 75)
            return

    print("\nGiai đoạn 1: Đang phối hợp tìm chiến lược thỏa mãn K-Anonymity toàn cục...")
    valid_strategy = None
    final_group_counts = None
    
    for strategy in get_all_strategies():
        is_valid, group_classes = check_global_k_anonymity(strategy)
        if is_valid:
            valid_strategy = strategy
            final_group_counts = group_classes
            break

    if not valid_strategy:
        print("\nKết quả: THẤT BẠI. Dữ liệu không thể ẩn danh với các cấu hình hiện tại.")
        print("=" * 75)
        return

    print(f"-> Đã chốt chiến lược an toàn toàn cục: {valid_strategy}")

    print("\nGiai đoạn 2: Tiến hành lấy dữ liệu đã ẩn danh từ các Node phân tán...")
    secure_records = collect_secure_records(valid_strategy)
    anonymized_df = pd.DataFrame(secure_records)
    
    original_records_mock = []
    for node_name, base_url in NODE_ENDPOINTS.items():
        res = requests.post(f"{base_url}/anonymized-records", json={"age_level": 0, "zip_level": 0, "gender_level": 0})
        original_records_mock.extend(res.json().get("records", []))
    original_df = pd.DataFrame(original_records_mock)

    metrics = calculate_information_loss(original_df, anonymized_df)

    anonymized_df.to_csv(OUTPUT_DIR / "anonymized_result.csv", index=False)
    final_group_counts.to_csv(OUTPUT_DIR / "equivalence_classes.csv", index=False)
    pd.DataFrame([metrics]).to_csv(OUTPUT_DIR / "metrics.csv", index=False)

    print("\n" + "=" * 30 + " KẾT QUẢ PASS " + "=" * 30)
    print(f"Tổng số bản ghi thu thập phân tán toàn mạng: {len(anonymized_df)}")
    print(f"Tỷ lệ mất mát thông tin (Information Loss Ratio): {metrics['information_loss_ratio'] * 100}%")
    print("Dữ liệu xuất bản an toàn đã được lưu vào thư mục /output.")
    print("=" * 75)

if __name__ == "__main__":
    main()
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def show_devices(devices_list):
    """Hiển thị danh sách thiết bị dưới dạng bảng."""
    logger.debug(f"Đang hiển thị danh sách {len(devices_list)} thiết bị")
    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return
    # Tiêu đề bảng
    print(f"{'MÃ THIẾT BỊ':<12} | {'VỊ TRÍ PHÂN XƯỞNG':<25} | {'CHỈ SỐ CŨ':>12} | {'CHỈ SỐ MỚI':>12} | {'TRẠNG THÁI':<10}")
    print("-" * 80)
    for device in devices_list:
        print(f"{device['id']:<12} | {device['location']:<25} | {device['old_index']:>12.2f} | {device['new_index']:>12.2f} | {device['status']:<10}")

def update_indices(devices_list):
    """Cập nhật chỉ số điện cho thiết bị."""
    logger.debug("Bắt đầu cập nhật chỉ số điện")
    if not devices_list:
        print("[Lỗi]: Không có thiết bị nào để cập nhật!")
        return

    while True:
        try:
            device_id = input("Nhập mã thiết bị cần cập nhật chỉ số: ").strip()
            if not device_id:
                print("[Lỗi] (ERR-E01): Mã thiết bị không được để trống!")
                continue

            # Tìm thiết bị
            device = next((d for d in devices_list if d['id'] == device_id), None)
            if not device:
                print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
                return

            # Nhập old_index
            while True:
                try:
                    old_index_input = input("Nhập chỉ số cũ: ").strip()
                    old_index = float(old_index_input)
                    if old_index < 0:
                        raise ValueError
                    break
                except ValueError:
                    print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                    logger.error("Nhập sai định dạng chỉ số cũ")

            # Nhập new_index
            while True:
                try:
                    new_index_input = input("Nhập chỉ số mới: ").strip()
                    new_index = float(new_index_input)
                    if new_index < 0:
                        raise ValueError
                    if new_index < old_index:
                        print("[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                        logger.warning("Chỉ số mới nhỏ hơn cũ")
                        continue
                    break
                except ValueError:
                    print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                    logger.error("Nhập sai định dạng chỉ số mới")

            # Cập nhật
            device['old_index'] = old_index
            device['new_index'] = new_index
            print(f"[Thành công]: Đã check-in số liệu cho thiết bị {device_id}")
            logger.info(f"Đã check-in số liệu cho thiết bị {device_id}")
            return
        except Exception as e:
            logger.error(f"Lỗi không mong đợi: {e}")
            print("[Lỗi]: Có lỗi xảy ra trong quá trình cập nhật!")
            return

def trigger_overload_alert(devices_list):
    """Kích hoạt cảnh báo quá tải."""
    logger.debug("Bắt đầu trigger overload alert")
    if not devices_list:
        print("[Lỗi]: Không có thiết bị nào!")
        return

    while True:
        try:
            device_id = input("Nhập mã thiết bị cần kích hoạt cảnh báo: ").strip()
            if not device_id:
                print("[Lỗi] (ERR-E01): Mã thiết bị không được để trống!")
                continue

            device = next((d for d in devices_list if d['id'] == device_id), None)
            if not device:
                print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
                return

            consumption = device['new_index'] - device['old_index']
            if consumption > 5000:
                if device['status'] == "Overload":
                    print("[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!")
                    logger.warning(f"Thiết bị {device_id} đã ở trạng thái OVERLOAD")
                    return
                else:
                    device['status'] = "Overload"
                    print(f"[Thành công]: Thiết bị {device_id} đã được chuyển sang trạng thái OVERLOAD")
                    logger.warning(f"[Cảnh báo]: Thiết bị {device_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
                    return
            else:
                print(f"[Lỗi]: Lượng tiêu thụ ({consumption:.2f} kWh) chưa vượt ngưỡng 5000 kWh.")
                return
        except Exception as e:
            logger.error(f"Lỗi: {e}")
            print("[Lỗi]: Có lỗi xảy ra!")
            return

def calculate_energy_financials(devices_list):
    """Tính toán tài chính năng lượng. Trả về tuple (total_kwh, discount_percent, total_cost_after)."""
    logger.debug(f"Đang tính toán chi phí cho {len(devices_list)} thiết bị")
    if not devices_list:
        return (0.0, 0.0, 0.0)

    total_kwh = 0.0
    for device in devices_list:
        consumption = device['new_index'] - device['old_index']
        total_kwh += max(0, consumption)  # Tránh âm

    if total_kwh >= 50000:
        discount_percent = 3.0
    else:
        discount_percent = 0.0

    base_cost = total_kwh * 3000
    discount_amount = base_cost * (discount_percent / 100)
    total_cost_after = base_cost - discount_amount

    return (total_kwh, discount_percent, total_cost_after)

def main():
    # Dữ liệu mẫu
    devices_list = [
        {"id": "M01", "location": "Mechanical Shop A", "old_index": 1200.5, "new_index": 1850.75, "status": "Normal"},
        {"id": "M02", "location": "Assembly Line B", "old_index": 45000.0, "new_index": 52000.0, "status": "Normal"},
        {"id": "M03", "location": "Warehouse C", "old_index": 800.0, "new_index": 950.0, "status": "Normal"}
    ]

    while True:
        print("\n=== HỆ THỐNG GIÁM SÁT TIÊU HAO NĂNG LƯỢNG ===")
        print("1. Xem danh sách thiết bị giám sát")
        print("2. Cập nhật chỉ số điện tiêu thụ")
        print("3. Kích hoạt trạng thái cảnh báo quá tải")
        print("4. Tính tổng lượng điện & Chi phí năng lượng")
        print("5. Thoát chương trình")
        
        try:
            choice = input("\nNhập lựa chọn (1-5): ").strip()
            option = int(choice)
            
            if option == 1:
                show_devices(devices_list)
            elif option == 2:
                update_indices(devices_list)
            elif option == 3:
                trigger_overload_alert(devices_list)
            elif option == 4:
                total_kwh, discount, total_cost = calculate_energy_financials(devices_list)
                print("\n=== BÁO CÁO TÀI CHÍNH NĂNG LƯỢNG ===")
                print(f"Tổng lượng điện tiêu thụ: {total_kwh:.2f} kWh")
                print(f"Tỷ lệ chiết khấu: {discount}%")
                print(f"Tổng chi phí sau chiết khấu: {total_cost:,.2f} VND")
                logger.info(f"Tính toán tài chính hoàn tất: {total_kwh:.2f} kWh, chiết khấu {discount}%")
            elif option == 5:
                print("Đang thoát chương trình...")
                logger.info("Người dùng thoát chương trình")
                break
            else:
                print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
        except ValueError:
            print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
            logger.error("Nhập sai lựa chọn menu")
        except Exception as e:
            logger.error(f"Lỗi menu: {e}")
            print("[Lỗi]: Có lỗi không mong đợi!")

if __name__ == "__main__":
    main()
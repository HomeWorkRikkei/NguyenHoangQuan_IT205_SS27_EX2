from abc import ABC, abstractmethod

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        if not self.validate_product_code(product_code):
            raise ValueError("Mã sản phẩm không hợp lệ!")
        self._product_code = product_code
        self._product_name = None
        self.product_name = product_name
        self.__stock_quantity = 0

    @property
    def product_code(self):
        return self._product_code

    @property
    def product_name(self):
        return self._product_name

    @product_name.setter
    def product_name(self, value):
        self._product_name = " ".join(value.strip().upper().split())

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    @stock_quantity.setter
    def _set_stock_quantity(self, value):
        self.__stock_quantity = value

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        return isinstance(product_code, str) and len(product_code) == 10 and product_code[0].isalpha()

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature):
        super().__init__(product_code, product_name)
        self.required_temperature = float(required_temperature)

    def import_stock(self, quantity):
        if quantity <= 0:
            return False
        self._set_stock_quantity = self.stock_quantity + quantity
        return True

    def export_stock(self, quantity):
        if quantity <= 0 or self.stock_quantity < quantity * 1.05:
            return False
        loss = quantity * 0.05
        total_deduct = quantity + loss
        self._set_stock_quantity = self.stock_quantity - total_deduct
        print(f"Số lượng yêu cầu: {quantity} đơn vị")
        print(f"Số lượng hao hụt bảo quản (5%): {loss} đơn vị")
        print(f"Tổng số lượng khấu trừ trong kho: {total_deduct} đơn vị")
        return True

    def apply_cooling_cost(self):
        cost = self.stock_quantity * abs(self.required_temperature) * 42
        return cost


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit=500):
        super().__init__(product_code, product_name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if quantity <= 0 or self.stock_quantity + quantity > self.max_safety_limit:
            return False
        self._set_stock_quantity = self.stock_quantity + quantity
        return True

    def export_stock(self, quantity):
        if quantity <= 0 or self.stock_quantity < quantity:
            return False
        self._set_stock_quantity = self.stock_quantity - quantity
        return True


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, product_name, required_temperature, max_safety_limit=200):
        ColdStorageProduct.__init__(self, product_code, product_name, required_temperature)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if self.stock_quantity + quantity > self.max_safety_limit:
            return False
        return ColdStorageProduct.import_stock(self, quantity)

    def export_stock(self, quantity):
        return ColdStorageProduct.export_stock(self, quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        if product.export_stock(quantity):
            return True
        return False


class DHLCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống DHL]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        if product.export_stock(quantity):
            return True
        return False


def dispatch_to_carrier(carrier_agent, product, quantity):
    if not hasattr(carrier_agent, "ship_package"):
        print("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật.")
        return
    print("Xác thực đối tác bằng Duck Typing thành công!")
    if carrier_agent.ship_package(product, quantity):
        print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {quantity} đơn vị.")
        print(f"Số lượng tồn kho cập nhật: {product.stock_quantity} đơn vị.")
    else:
        print("Giao dịch vận chuyển thất bại.")


def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới (Chọn loại sản phẩm)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
        print("7. Thoát chương trình")
        print("==========================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
            print("1. Cold Storage Product (Hàng Đông Lạnh)")
            print("2. Hazardous Product (Hàng Nguy Hiểm)")
            print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
            type_choice = input("Chọn loại sản phẩm (1-3): ").strip()
            
            code = input("Nhập mã sản phẩm 10 ký tự: ").strip()
            if not BaseProduct.validate_product_code(code):
                print("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự.")
                continue
                
            name = input("Nhập tên sản phẩm: ").strip()
            
            try:
                if type_choice == "1":
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): ").strip())
                    current_product = ColdStorageProduct(code, name, temp)
                    print("Đăng ký sản phẩm Đông Lạnh thành công!")
                elif type_choice == "2":
                    limit = int(input("Nhập hạn mức an toàn tối đa (mặc định 500): ").strip() or 500)
                    current_product = HazardousProduct(code, name, limit)
                    print("Đăng ký sản phẩm Nguy Hiểm thành công!")
                elif type_choice == "3":
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): ").strip())
                    limit = int(input("Nhập hạn mức an toàn tối đa (mặc định 200): ").strip() or 200)
                    current_product = HybridPremiumProduct(code, name, temp, limit)
                    print("Đăng ký sản phẩm Lai Cao Cấp thành công!")
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue
                
                products.append(current_product)
                print(f"Tên sản phẩm: {current_product.product_name}")
            except Exception as e:
                print(f"Lỗi: {e}")

        elif choice == "2":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue
            print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
            print(f"Loại sản phẩm: {current_product.__class__.__name__}")
            print(f"Chuỗi kho: {current_product.warehouse_name}")
            print(f"Mã sản phẩm: {current_product.product_code}")
            print(f"Tên sản phẩm: {current_product.product_name}")
            print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
            if hasattr(current_product, "required_temperature"):
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
            if hasattr(current_product, "max_safety_limit"):
                print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
            print(f"MRO: {[cls.__name__ for cls in current_product.__class__.__mro__]}")

        elif choice == "3":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue
            print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
            print("1. Nhập kho")
            print("2. Xuất kho")
            tx = input("Chọn giao dịch (1-2): ").strip()
            qty = float(input("Nhập số lượng: ").strip())
            
            if tx == "1":
                if current_product.import_stock(qty):
                    print("Nhập kho thành công!")
                    print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
                else:
                    if hasattr(current_product, "max_safety_limit") and current_product.stock_quantity + qty > current_product.max_safety_limit:
                        print(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {current_product.max_safety_limit}).")
                    else:
                        print("Giao dịch thất bại!")
            elif tx == "2":
                if current_product.export_stock(qty):
                    print("Xuất kho thành công!")
                else:
                    print("Giao dịch thất bại! Số dư tồn kho không đủ.")

        elif choice == "4":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue
            if isinstance(current_product, (ColdStorageProduct, HybridPremiumProduct)):
                print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
                print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                cost = current_product.apply_cooling_cost()
                print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")
            else:
                print("Tính năng không hỗ trợ cho loại sản phẩm này.")

        elif choice == "5":
            if not current_product or len(products) < 2:
                print("Hệ thống cần ít nhất 2 sản phẩm để so sánh/gộp.")
                continue
            print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO (OPERATOR OVERLOADING) ---")
            print(f"Sản phẩm hiện tại (A): {current_product.product_name} (Tồn kho: {current_product.stock_quantity} đơn vị)")
            for i, p in enumerate(products):
                if p != current_product:
                    print(f"[{i}] {p.product_code} ({p.product_name} - Tồn kho: {p.stock_quantity} đơn vị)")
            idx = int(input("Chọn sản phẩm đối ứng (B): ").strip())
            other = products[idx]
            
            is_less = current_product < other
            total = current_product + other
            comp = "ÍT HƠN" if is_less else "LỚN HƠN HOẶC BẰNG"
            print(f"[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A {comp} tồn kho sản phẩm B.")
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total} đơn vị.")

        elif choice == "6":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue
            print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
            print("1. Vận chuyển qua đối tác FedEx")
            print("2. Vận chuyển qua đối tác DHL")
            print("3. Thử nghiệm đối tác lỗi (Edge Case)")
            carrier_choice = input("Chọn đối tác vận chuyển (1-3): ").strip()
            qty = float(input("Nhập số lượng hàng hóa bàn giao: ").strip())
            
            if carrier_choice == "1":
                agent = FedExCarrier()
            elif carrier_choice == "2":
                agent = DHLCarrier()
            else:
                agent = object()
                
            dispatch_to_carrier(agent, current_product, qty)

        elif choice == "7":
            print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break

if __name__ == "__main__":
    main()
# Class Diagram - Aplikasi Manajemen Stok Gudang (Python & Qt Designer)

Dokumen ini berisi perancangan **Class Diagram** untuk **Aplikasi Desktop Manajemen Stok Gudang** berbasis **Python (PyQt6 / PySide6)** dan **Qt Designer**. Architecture ini menerapkan pola **MVC (Model-View-Controller)** / **Layered Architecture** untuk menjaga keterpisahan antara antarmuka UI, logika bisnis, dan pengolahan data database.

---

## 1. Arsitektur Komponen System

Aplikasi ini dibagi menjadi 3 Layer Utama:
1. **View Layer (PyQt6 / UI)**: Menangani antarmuka antarmuka pengguna yang dirancang melalui **Qt Designer** (`.ui` files) dan dihubungkan via modul PySide6/PyQt6 (`QMainWindow`, `QWidget`, `QDialog`).
2. **Controller Layer (Business Logic)**: Menangani validasi input, pengolahan transaksi (Inbound, Outbound, Stok Opname), pemrosesan selisih stok opname, pencetakan laporan, dan penulisan *Audit Trail*.
3. **Model / Data Access Layer**: Menangani struktur data entitas (User, Product, Category, Supplier, StockTransaction, ActivityLog) serta komunikasi query ke Database (SQLite/MySQL via `DatabaseManager`).

---

## 2. Mermaid Class Diagram Code

Kode Mermaid di bawah ini dapat langsung dirender di GitHub Markdown, VS Code, atau [Mermaid Live Editor](https://mermaid.live).

```mermaid
classDiagram
    direction TB

    %% ==================== VIEW LAYER ====================
    class LoginWindow {
        +QLineEdit txtUsername
        +QLineEdit txtPassword
        +QPushButton btnLogin
        +on_login_click()
        +show_error(message)
    }

    class MainWindow {
        +QStackedWidget stackedWidget
        +QListWidget sidebarNav
        +QLabel lblCurrentUser
        +setup_ui_by_role(role)
        +navigate_to_page(index)
    }

    class UserManagementWidget {
        +QTableWidget tblUsers
        +QPushButton btnAddUser
        +QPushButton btnEditUser
        +QPushButton btnDeleteUser
        +load_user_table()
        +on_add_user()
        +on_edit_user()
    }

    class ProductManagementWidget {
        +QTableWidget tblProducts
        +QLineEdit txtSearch
        +QPushButton btnAddProduct
        +load_product_table()
        +load_category_combo()
        +on_add_product()
    }

    class InboundTransactionWidget {
        +QComboBox cbSupplier
        +QComboBox cbProduct
        +QSpinBox txtQuantity
        +QPushButton btnSubmitInbound
        +on_submit_inbound()
    }

    class OutboundTransactionWidget {
        +QComboBox cbProduct
        +QSpinBox txtQuantity
        +QLineEdit txtRecipient
        +QPushButton btnSubmitOutbound
        +on_submit_outbound()
    }

    class StockOpnameWidget {
        +QComboBox cbProduct
        +QLabel lblSystemStock
        +QSpinBox txtPhysicalStock
        +QComboBox cbReason
        +QTextEdit txtNotes
        +QPushButton btnSaveOpname
        +calculate_difference()
        +on_save_opname()
    }

    class DashboardWidget {
        +QLabel lblTotalAssets
        +QLabel lblMinStockAlert
        +QChartView chartStockMovement
        +load_summary_widgets()
    }

    class AuditLogWidget {
        +QTableWidget tblLogs
        +QDateEdit dtFilterDate
        +load_logs()
    }

    class ReportWidget {
        +QDateEdit dtStartDate
        +QDateEdit dtEndDate
        +QPushButton btnExportPDF
        +QPushButton btnExportCSV
        +on_export_pdf()
        +on_export_csv()
    }

    %% ==================== CONTROLLER LAYER ====================
    class AuthController {
        -UserModel user_model
        -ActivityLogController log_controller
        +authenticate(username, password) User
        +get_current_session() User
    }

    class UserController {
        -UserModel user_model
        +create_user(username, password, name, role) bool
        +update_user(user_id, name, role) bool
        +delete_user(user_id) bool
        +get_all_users() List~User~
    }

    class InventoryController {
        -ProductModel product_model
        -CategoryModel category_model
        -SupplierModel supplier_model
        +save_product(product_data) bool
        +update_product(product_id, data) bool
        +delete_product(product_id) bool
        +get_all_products() List~Product~
        +check_min_stock_alerts() List~Product~
    }

    class StockTransactionController {
        -ProductModel product_model
        -StockTransactionModel transaction_model
        -ActivityLogController log_controller
        +process_inbound(product_id, supplier_id, qty, user_id) bool
        +process_outbound(product_id, qty, recipient, user_id) bool
        +process_stock_opname(product_id, physical_qty, reason, notes, user_id) bool
    }

    class ActivityLogController {
        -ActivityLogModel log_model
        +log_action(user_id, action, description) bool
        +fetch_all_logs() List~ActivityLog~
    }

    class ReportController {
        -StockTransactionModel transaction_model
        -ProductModel product_model
        +generate_stock_report() Dataframe
        +export_to_pdf(report_type, start_date, end_date) String
        +export_to_csv(report_type, start_date, end_date) String
        +get_dashboard_analytics() Dict
    }

    %% ==================== MODEL LAYER ====================
    class DatabaseManager {
        -String db_path
        -QSqlDatabase connection
        +connect()
        +execute_query(sql, params) QSqlQuery
        +execute_transaction(queries) bool
    }

    class UserModel {
        +int user_id
        +String username
        +String password_hash
        +String full_name
        +String role
        +find_by_username(username)
        +create(data)
        +all()
    }

    class ProductModel {
        +int product_id
        +String sku
        +String product_name
        +int category_id
        +String unit
        +int min_stock
        +int current_stock
        +float purchase_price
        +float selling_price
        +update_stock_quantity(product_id, qty_change)
        +set_exact_stock(product_id, exact_qty)
    }

    class CategoryModel {
        +int category_id
        +String category_name
        +String description
        +all()
    }

    class SupplierModel {
        +int supplier_id
        +String supplier_name
        +String phone
        +String email
        +String address
        +all()
    }

    class StockTransactionModel {
        +int transaction_id
        +String transaction_code
        +String transaction_type
        +int product_id
        +int user_id
        +int supplier_id
        +int quantity
        +String reason
        +String notes
        +DateTime created_at
        +insert_transaction(data)
        +get_history(filter_params)
    }

    class ActivityLogModel {
        +int log_id
        +int user_id
        +String action
        +String description
        +DateTime timestamp
        +insert_log(user_id, action, desc)
        +get_recent_logs()
    }

    %% ==================== RELATIONS ====================
    %% View uses Controller
    LoginWindow ..> AuthController
    MainWindow ..> AuthController
    UserManagementWidget ..> UserController
    ProductManagementWidget ..> InventoryController
    InboundTransactionWidget ..> StockTransactionController
    OutboundTransactionWidget ..> StockTransactionController
    StockOpnameWidget ..> StockTransactionController
    DashboardWidget ..> ReportController
    AuditLogWidget ..> ActivityLogController
    ReportWidget ..> ReportController

    %% Controller uses Model & Database
    AuthController ..> UserModel
    AuthController ..> ActivityLogController
    UserController ..> UserModel
    InventoryController ..> ProductModel
    InventoryController ..> CategoryModel
    InventoryController ..> SupplierModel
    StockTransactionController ..> ProductModel
    StockTransactionController ..> StockTransactionModel
    StockTransactionController ..> ActivityLogController
    ActivityLogController ..> ActivityLogModel
    ReportController ..> StockTransactionModel
    ReportController ..> ProductModel

    %% Models use DatabaseManager
    UserModel ..> DatabaseManager
    ProductModel ..> DatabaseManager
    CategoryModel ..> DatabaseManager
    SupplierModel ..> DatabaseManager
    StockTransactionModel ..> DatabaseManager
    ActivityLogModel ..> DatabaseManager

    %% Model Entity Relationships
    ProductModel "1" -- "*" CategoryModel : Belongs To
    StockTransactionModel "*" -- "1" ProductModel : Refers To
    StockTransactionModel "*" -- "1" UserModel : Done By
    StockTransactionModel "*" -- "0..1" SupplierModel : Involves
    ActivityLogModel "*" -- "1" UserModel : Logged For
```

---

## 3. Penjelasan Setiap Class Menurut Layer

### A. Model Layer (Data & Persistensi Database)
* **`DatabaseManager`**: Mengelola koneksi SQLite/MySQL dan mendukung transaksi eksekusi query (*atomic transactions* untuk penyesuaian stok opname dan log).
* **`UserModel`**: Menyimpan data akun pengguna dan melakukan verifikasi kata sandi ter-hash (bcrypt/SHA-256).
* **`ProductModel`**: Menyimpan master data barang, stok minimum, serta metode `update_stock_quantity()` (untuk kulaan & barang keluar) dan `set_exact_stock()` (untuk penyesuaian stok opname).
* **`CategoryModel` & `SupplierModel`**: Menyimpan master data kategori dan data supplier.
* **`StockTransactionModel`**: Menyimpan riwayat setiap mutasi stok (`IN` untuk Pembelian, `OUT` untuk Barang Keluar, `ADJUSTMENT` untuk Stok Opname). Menyimpan atribut alasan (`reason`: *Hilang, Rusak, Expired*) jika ada selisih opname.
* **`ActivityLogModel`**: Menyimpan log audit otomatis (*who, what, when*) saat terjadi aktivitas di aplikasi.

### B. Controller / Service Layer (Logika Bisnis)
* **`AuthController`**: Memvalidasi login user dan menentukan hak akses tampilan berdasarkan *role* (Admin, Staf Gudang, Manajer Gudang).
* **`UserController`**: Eksekusi pembuatan, pengubahan, dan penghapusan akun oleh **Admin**.
* **`InventoryController`**: Eksekusi CRUD barang, kategori, dan supplier oleh **Staf Gudang**.
* **`StockTransactionController`**:
  * **Inbound (Kulaan)**: Menambah kuantitas stok barang & membuat riwayat mutasi `IN`.
  * **Outbound**: Mengurangi stok barang & membuat riwayat mutasi `OUT`.
  * **Stok Opname**: Menghitung selisih (`Stok Fisik - Stok Catatan`). Mengubah stok sistem menjadi stok fisik, mencatat alasan (*Hilang/Rusak/Expired*), dan otomatis memicu `ActivityLogController` untuk audit trail Manajer.
* **`ActivityLogController`**: Menulis dan mengambil riwayat aktivitas sistem untuk dipantau Manajer.
* **`ReportController`**: Menghasilkan data grafik dashboard dan melakukan ekspor laporan ke format PDF / CSV.

### C. View Layer (PyQt6 / Qt Designer UI)
* **`MainWindow`**: Container utama dengan sidebar navigasi. Halaman di dalam `QStackedWidget` akan ditampilkan secara dinamis sesuai *role* user yang login.
* **`UserManagementWidget`**: Halaman khusus **Admin** untuk mengelola data user.
* **`ProductManagementWidget`**, **`InboundTransactionWidget`**, **`OutboundTransactionWidget`**, **`StockOpnameWidget`**: Halaman operasional khusus **Staf Gudang**.
* **`DashboardWidget`**, **`AuditLogWidget`**, **`ReportWidget`**: Halaman pengawasan dan analytics khusus **Manajer Gudang**.

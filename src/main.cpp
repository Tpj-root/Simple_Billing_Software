#include <iostream>
#include <mariadb/mysql.h>
#include <string>
#include <vector>
#include <iomanip>
#include <ctime>

struct Product {
    int id;
    std::string name;
    double price;
    int stock;
};

class BillingSystem {
private:
    MYSQL* conn;
    
public:
    BillingSystem() {
        conn = mysql_init(NULL);
        if (!mysql_real_connect(conn, "localhost", "root", "111", "supermarket", 0, NULL, 0)) {
            std::cout << "Database Connection Failed!\n";
            exit(1);
        }
    }
    
    ~BillingSystem() {
        mysql_close(conn);
    }
    
    void showProducts() {
        std::string query = "SELECT id, name, price, stock FROM products WHERE stock > 0";
        mysql_query(conn, query.c_str());
        
        MYSQL_RES* res = mysql_store_result(conn);
        MYSQL_ROW row;
        
        std::cout << "\n=== AVAILABLE PRODUCTS ===\n";
        std::cout << std::setw(3) << "ID" << std::setw(15) << "Name" 
                  << std::setw(10) << "Price" << std::setw(8) << "Stock\n";
        std::cout << "--------------------------------\n";
        
        while ((row = mysql_fetch_row(res))) {
            std::cout << std::setw(3) << row[0] << std::setw(15) << row[1] 
                      << std::setw(10) << row[2] << std::setw(8) << row[3] << "\n";
        }
        mysql_free_result(res);
    }
    
    Product getProduct(int id) {
        Product p;
        std::string query = "SELECT id, name, price, stock FROM products WHERE id = " + std::to_string(id);
        mysql_query(conn, query.c_str());
        
        MYSQL_RES* res = mysql_store_result(conn);
        MYSQL_ROW row = mysql_fetch_row(res);
        
        if (row) {
            p.id = std::stoi(row[0]);
            p.name = row[1];
            p.price = std::stod(row[2]);
            p.stock = std::stoi(row[3]);
        }
        mysql_free_result(res);
        return p;
    }
    
    void processBill() {
        std::vector<std::pair<Product, int>> cart;
        double total = 0;
        int productId, quantity;
        char more;
        
        do {
            showProducts();
            std::cout << "\nEnter Product ID: ";
            std::cin >> productId;
            std::cout << "Enter Quantity: ";
            std::cin >> quantity;
            
            Product p = getProduct(productId);
            if (p.id == 0) {
                std::cout << "Invalid Product ID!\n";
                continue;
            }
            
            if (p.stock < quantity) {
                std::cout << "Insufficient stock! Available: " << p.stock << "\n";
                continue;
            }
            
            cart.push_back({p, quantity});
            total += p.price * quantity;
            
            // Update stock
            std::string updateQuery = "UPDATE products SET stock = stock - " + 
                                    std::to_string(quantity) + " WHERE id = " + std::to_string(productId);
            mysql_query(conn, updateQuery.c_str());
            
            std::cout << "Add more products? (y/n): ";
            std::cin >> more;
            
        } while (more == 'y' || more == 'Y');
        
        printBill(cart, total);
        saveBillToDB(cart, total);
    }
    
    void printBill(const std::vector<std::pair<Product, int>>& cart, double total) {
        std::cout << "\n\n=== SUPERMARKET BILL ===\n";
        std::cout << std::setw(15) << "Product" << std::setw(8) << "Qty" 
                  << std::setw(10) << "Price" << std::setw(12) << "Subtotal\n";
        std::cout << "-------------------------------------\n";
        
        for (const auto& item : cart) {
            double subtotal = item.first.price * item.second;
            std::cout << std::setw(15) << item.first.name 
                      << std::setw(8) << item.second 
                      << std::setw(10) << item.first.price 
                      << std::setw(12) << subtotal << "\n";
        }
        
        std::cout << "-------------------------------------\n";
        std::cout << std::setw(33) << "TOTAL: $" << total << "\n\n";
    }
    
    void saveBillToDB(const std::vector<std::pair<Product, int>>& cart, double total) {
        time_t now = time(0);
        std::string timestamp = ctime(&now);
        timestamp.pop_back(); // remove newline
        
        std::string insertBill = "INSERT INTO sales (total_amount, sale_date) VALUES (" + 
                                std::to_string(total) + ", NOW())";
        mysql_query(conn, insertBill.c_str());
        
        int billId = mysql_insert_id(conn);
        
        for (const auto& item : cart) {
            std::string insertItem = "INSERT INTO sale_items (sale_id, product_id, quantity, price) VALUES (" +
                                   std::to_string(billId) + ", " + std::to_string(item.first.id) + ", " +
                                   std::to_string(item.second) + ", " + std::to_string(item.first.price) + ")";
            mysql_query(conn, insertItem.c_str());
        }
        
        std::cout << "Bill saved to database! Bill ID: " << billId << "\n";
    }
    
    bool login() {
        std::string username, password;
        std::cout << "=== LOGIN ===\n";
        std::cout << "Username: ";
        std::cin >> username;
        std::cout << "Password: ";
        std::cin >> password;
        
        // Simple authentication - in production use hashed passwords
        return (username == "admin" && password == "123");
    }
};

int main() {
    BillingSystem system;
    
    if (!system.login()) {
        std::cout << "Login failed!\n";
        return 1;
    }
    
    std::cout << "Login successful!\n";
    
    while (true) {
        std::cout << "\n=== SUPERMARKET BILLING SYSTEM ===\n";
        std::cout << "1. New Bill\n";
        std::cout << "2. Exit\n";
        std::cout << "Choice: ";
        
        int choice;
        std::cin >> choice;
        
        switch (choice) {
            case 1:
                system.processBill();
                break;
            case 2:
                std::cout << "Goodbye!\n";
                return 0;
            default:
                std::cout << "Invalid choice!\n";
        }
    }
    
    return 0;
}

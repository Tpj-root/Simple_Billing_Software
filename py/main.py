import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import mysql.connector
from datetime import datetime

class BillingSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Supermarket Billing System")
        self.root.geometry("800x600")
        
        # Database connection
        self.db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="111",
            database="supermarket"
        )
        
        self.cart = []
        self.total = 0.0
        
        self.create_login_screen()
    
    def create_login_screen(self):
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Login frame
        login_frame = ttk.Frame(self.root, padding="20")
        login_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        ttk.Label(login_frame, text="Supermarket Billing System", font=('Arial', 16)).grid(row=0, column=0, columnspan=2, pady=10)
        
        ttk.Label(login_frame, text="Username:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(login_frame, width=20)
        self.username_entry.grid(row=1, column=1, pady=5)
        
        ttk.Label(login_frame, text="Password:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(login_frame, width=20, show="*")
        self.password_entry.grid(row=2, column=1, pady=5)
        
        ttk.Button(login_frame, text="Login", command=self.login).grid(row=3, column=0, columnspan=2, pady=10)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.login())
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if username == "admin" and password == "123":
            self.create_main_screen()
        else:
            messagebox.showerror("Error", "Invalid username or password!")
    
    def create_main_screen(self):
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        ttk.Label(main_frame, text="SUPERMARKET BILLING SYSTEM", 
                 font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=3, pady=10)
        
        # Products frame
        products_frame = ttk.LabelFrame(main_frame, text="Available Products", padding="10")
        products_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Products treeview
        columns = ('ID', 'Name', 'Price', 'Stock')
        self.products_tree = ttk.Treeview(products_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.products_tree.heading(col, text=col)
            self.products_tree.column(col, width=100)
        
        self.products_tree.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar for products
        scrollbar = ttk.Scrollbar(products_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        scrollbar.grid(row=0, column=2, sticky=(tk.N, tk.S))
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        
        # Add to cart frame
        cart_frame = ttk.LabelFrame(main_frame, text="Add to Cart", padding="10")
        cart_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        ttk.Label(cart_frame, text="Product ID:").grid(row=0, column=0, sticky=tk.W)
        self.product_id_entry = ttk.Entry(cart_frame, width=10)
        self.product_id_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(cart_frame, text="Quantity:").grid(row=0, column=2, sticky=tk.W, padx=(20,0))
        self.quantity_entry = ttk.Entry(cart_frame, width=10)
        self.quantity_entry.grid(row=0, column=3, padx=5)
        
        ttk.Button(cart_frame, text="Add to Cart", command=self.add_to_cart).grid(row=0, column=4, padx=10)
        
        # Cart frame
        cart_display_frame = ttk.LabelFrame(main_frame, text="Current Cart", padding="10")
        cart_display_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        self.cart_text = scrolledtext.ScrolledText(cart_display_frame, width=60, height=8)
        self.cart_text.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Total label
        self.total_label = ttk.Label(cart_display_frame, text="Total: $0.00", font=('Arial', 12, 'bold'))
        self.total_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(buttons_frame, text="Process Bill", command=self.process_bill).grid(row=0, column=0, padx=5)
        ttk.Button(buttons_frame, text="Clear Cart", command=self.clear_cart).grid(row=0, column=1, padx=5)
        ttk.Button(buttons_frame, text="Refresh Products", command=self.load_products).grid(row=0, column=2, padx=5)
        ttk.Button(buttons_frame, text="Logout", command=self.create_login_screen).grid(row=0, column=3, padx=5)
        
        # Load products
        self.load_products()
        self.update_cart_display()
    
    def load_products(self):
        # Clear existing items
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        try:
            cursor = self.db_connection.cursor()
            cursor.execute("SELECT id, name, price, stock FROM products WHERE stock > 0")
            
            for product in cursor.fetchall():
                self.products_tree.insert('', tk.END, values=product)
            
            cursor.close()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load products: {str(e)}")
    
    def add_to_cart(self):
        try:
            product_id = int(self.product_id_entry.get())
            quantity = int(self.quantity_entry.get())
            
            if quantity <= 0:
                messagebox.showerror("Error", "Quantity must be positive!")
                return
            
            cursor = self.db_connection.cursor()
            cursor.execute("SELECT id, name, price, stock FROM products WHERE id = %s", (product_id,))
            product_data = cursor.fetchone()
            
            if not product_data:
                messagebox.showerror("Error", "Invalid Product ID!")
                return
            
            if product_data[3] < quantity:
                messagebox.showerror("Error", f"Insufficient stock! Available: {product_data[3]}")
                return
            
            # Add to cart
            product = {
                'id': product_data[0],
                'name': product_data[1],
                'price': float(product_data[2]),
                'quantity': quantity
            }
            
            # Check if product already in cart
            for item in self.cart:
                if item['id'] == product_id:
                    item['quantity'] += quantity
                    break
            else:
                self.cart.append(product)
            
            self.total += product['price'] * quantity
            
            # Clear input fields
            self.product_id_entry.delete(0, tk.END)
            self.quantity_entry.delete(0, tk.END)
            
            self.update_cart_display()
            cursor.close()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for ID and Quantity!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add product: {str(e)}")
    
    def update_cart_display(self):
        self.cart_text.delete(1.0, tk.END)
        
        if not self.cart:
            self.cart_text.insert(tk.END, "Cart is empty")
        else:
            self.cart_text.insert(tk.END, f"{'Product':<20} {'Qty':<8} {'Price':<10} {'Subtotal':<10}\n")
            self.cart_text.insert(tk.END, "-" * 50 + "\n")
            
            for item in self.cart:
                subtotal = item['price'] * item['quantity']
                self.cart_text.insert(tk.END, 
                    f"{item['name']:<20} {item['quantity']:<8} ${item['price']:<9.2f} ${subtotal:<9.2f}\n")
        
        self.total_label.config(text=f"Total: ${self.total:.2f}")
    
    def clear_cart(self):
        self.cart.clear()
        self.total = 0.0
        self.update_cart_display()
    
    def process_bill(self):
        if not self.cart:
            messagebox.showwarning("Warning", "Cart is empty!")
            return
        
        try:
            cursor = self.db_connection.cursor()
            
            # Insert sale
            cursor.execute("INSERT INTO sales (total_amount, sale_date) VALUES (%s, NOW())", (self.total,))
            sale_id = cursor.lastrowid
            
            # Insert sale items and update stock
            for item in self.cart:
                cursor.execute(
                    "INSERT INTO sale_items (sale_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                    (sale_id, item['id'], item['quantity'], item['price'])
                )
                
                cursor.execute(
                    "UPDATE products SET stock = stock - %s WHERE id = %s",
                    (item['quantity'], item['id'])
                )
            
            self.db_connection.commit()
            
            # Generate bill receipt
            receipt = self.generate_receipt(sale_id)
            
            # Show receipt
            self.show_receipt(receipt)
            
            # Clear cart
            self.clear_cart()
            self.load_products()  # Refresh product stock
            
            cursor.close()
            
            messagebox.showinfo("Success", f"Bill processed successfully! Bill ID: {sale_id}")
            
        except Exception as e:
            self.db_connection.rollback()
            messagebox.showerror("Error", f"Failed to process bill: {str(e)}")
    
    def generate_receipt(self, sale_id):
        receipt = f"""
=== SUPERMARKET BILL ===
Bill ID: {sale_id}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'Product':<20} {'Qty':<8} {'Price':<10} {'Subtotal':<10}
{'-' * 50}
"""
        
        for item in self.cart:
            subtotal = item['price'] * item['quantity']
            receipt += f"{item['name']:<20} {item['quantity']:<8} ${item['price']:<9.2f} ${subtotal:<9.2f}\n"
        
        receipt += f"{'-' * 50}\n"
        receipt += f"{'TOTAL:':<38} ${self.total:.2f}\n"
        receipt += "Thank you for shopping with us!"
        
        return receipt
    
    def show_receipt(self, receipt):
        receipt_window = tk.Toplevel(self.root)
        receipt_window.title("Bill Receipt")
        receipt_window.geometry("500x400")
        
        receipt_text = scrolledtext.ScrolledText(receipt_window, width=60, height=20, font=('Courier', 10))
        receipt_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        receipt_text.insert(tk.END, receipt)
        receipt_text.config(state=tk.DISABLED)
        
        ttk.Button(receipt_window, text="Print", 
                  command=lambda: self.print_receipt(receipt)).pack(pady=5)
        ttk.Button(receipt_window, text="Close", 
                  command=receipt_window.destroy).pack(pady=5)
    
    def print_receipt(self, receipt):
        # Simple print to console - you can extend this to actual printer
        print(receipt)
        messagebox.showinfo("Print", "Receipt sent to console (extend for actual printer)")

def main():
    root = tk.Tk()
    app = BillingSystemGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()

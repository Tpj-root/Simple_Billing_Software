<?php
$servername = "localhost";
$username = "root";
$password = "111";
$dbname = "supermarket";

$conn = new mysqli($servername, $username, $password, $dbname);

if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}
?>

<!DOCTYPE html>
<html>
<head>
    <title>Supermarket Management</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .card { background: #f9f9f9; padding: 20px; margin: 10px 0; border-radius: 5px; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 8px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #4CAF50; color: white; }
        .form-group { margin: 10px 0; }
        input[type="text"], input[type="number"] { padding: 5px; width: 200px; }
        button { background: #4CAF50; color: white; padding: 10px 15px; border: none; cursor: pointer; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Supermarket Management System</h1>
        
        <!-- Sales Report -->
        <div class="card">
            <h2>Sales Report</h2>
            <?php
            $sql = "SELECT DATE(sale_date) as date, COUNT(*) as transactions, 
                    SUM(total_amount) as total FROM sales 
                    GROUP BY DATE(sale_date) ORDER BY date DESC LIMIT 10";
            $result = $conn->query($sql);
            ?>
            <table>
                <tr><th>Date</th><th>Transactions</th><th>Total Sales</th></tr>
                <?php while($row = $result->fetch_assoc()): ?>
                <tr>
                    <td><?php echo $row['date']; ?></td>
                    <td><?php echo $row['transactions']; ?></td>
                    <td>$<?php echo number_format($row['total'], 2); ?></td>
                </tr>
                <?php endwhile; ?>
            </table>
        </div>

        <!-- Product Sales -->
        <div class="card">
            <h2>Product Sales Report</h2>
            <?php
            $sql = "SELECT p.name, SUM(si.quantity) as total_sold, 
                    SUM(si.quantity * si.price) as revenue 
                    FROM sale_items si 
                    JOIN products p ON si.product_id = p.id 
                    GROUP BY p.id ORDER BY total_sold DESC";
            $result = $conn->query($sql);
            ?>
            <table>
                <tr><th>Product</th><th>Units Sold</th><th>Revenue</th></tr>
                <?php while($row = $result->fetch_assoc()): ?>
                <tr>
                    <td><?php echo $row['name']; ?></td>
                    <td><?php echo $row['total_sold']; ?></td>
                    <td>$<?php echo number_format($row['revenue'], 2); ?></td>
                </tr>
                <?php endwhile; ?>
            </table>
        </div>

        <!-- Product Management -->
        <div class="card">
            <h2>Product Management</h2>
            
            <!-- Add Product -->
            <h3>Add New Product</h3>
            <form method="POST">
                <div class="form-group">
                    <input type="text" name="name" placeholder="Product Name" required>
                </div>
                <div class="form-group">
                    <input type="number" step="0.01" name="price" placeholder="Price" required>
                </div>
                <div class="form-group">
                    <input type="number" name="stock" placeholder="Stock" required>
                </div>
                <button type="submit" name="add_product">Add Product</button>
            </form>

            <!-- Update Price -->
            <h3>Update Product Price</h3>
            <form method="POST">
                <div class="form-group">
                    <select name="product_id" required>
                        <option value="">Select Product</option>
                        <?php
                        $products = $conn->query("SELECT id, name FROM products");
                        while($product = $products->fetch_assoc()): ?>
                        <option value="<?php echo $product['id']; ?>"><?php echo $product['name']; ?></option>
                        <?php endwhile; ?>
                    </select>
                </div>
                <div class="form-group">
                    <input type="number" step="0.01" name="new_price" placeholder="New Price" required>
                </div>
                <button type="submit" name="update_price">Update Price</button>
            </form>

            <?php
            // Handle form submissions
            if (isset($_POST['add_product'])) {
                $name = $_POST['name'];
                $price = $_POST['price'];
                $stock = $_POST['stock'];
                
                $stmt = $conn->prepare("INSERT INTO products (name, price, stock) VALUES (?, ?, ?)");
                $stmt->bind_param("sdi", $name, $price, $stock);
                $stmt->execute();
                echo "<p>Product added successfully!</p>";
            }

            if (isset($_POST['update_price'])) {
                $product_id = $_POST['product_id'];
                $new_price = $_POST['new_price'];
                
                $stmt = $conn->prepare("UPDATE products SET price = ? WHERE id = ?");
                $stmt->bind_param("di", $new_price, $product_id);
                $stmt->execute();
                echo "<p>Price updated successfully!</p>";
            }
            ?>
        </div>

        <!-- Current Products -->
        <div class="card">
            <h2>Current Products</h2>
            <?php
            $sql = "SELECT * FROM products";
            $result = $conn->query($sql);
            ?>
            <table>
                <tr><th>ID</th><th>Name</th><th>Price</th><th>Stock</th></tr>
                <?php while($row = $result->fetch_assoc()): ?>
                <tr>
                    <td><?php echo $row['id']; ?></td>
                    <td><?php echo $row['name']; ?></td>
                    <td>$<?php echo number_format($row['price'], 2); ?></td>
                    <td><?php echo $row['stock']; ?></td>
                </tr>
                <?php endwhile; ?>
            </table>
        </div>
    </div>
</body>
</html>
<?php $conn->close(); ?>

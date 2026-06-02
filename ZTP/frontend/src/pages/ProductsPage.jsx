import { useState, useEffect, useMemo } from "react";
import { apiGet, apiPost } from "../api/client";
import Navbar from "../components/Navbar";

function ProductCard({ product }) {
    const [quantity, setQuantity] = useState(1);
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState("");

    async function handleAddToCart() {
        if (quantity > product.available_pieces) {
            setMessage("Brak tylu sztuk w magazynie!");
            return;
        }

        setLoading(true);
        setMessage("");
        try {
            await apiPost("/cart/items", {
                product_id: product.id,
                quantity: Number(quantity)
            });
            setMessage("Dodano do koszyka!");
        } catch (err) {
            setMessage(err.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <div style={{ border: "1px solid #ccc", padding: "15px", borderRadius: "8px", width: "250px" }}>
            <h4>{product.name}</h4>
            <p>Kategoria: {product.category?.name}</p>
            <p>Cena: <strong>{product.price} PLN</strong></p>
            <p>Dostępne sztuki: {product.available_pieces}</p>

            <div style={{ display: "flex", gap: "10px", marginTop: "10px" }}>
                <input
                    type="number"
                    min="1"
                    step="1"
                    max={product.available_pieces}
                    value={quantity}
                    onChange={(e) => setQuantity(e.target.value)}
                    style={{ width: "60px" }}
                />
                <button onClick={handleAddToCart} disabled={loading || product.available_pieces === 0}>
                    Dodaj
                </button>
            </div>
            {message && <p style={{ fontSize: "12px", color: message.includes("Dodano") ? "green" : "red" }}>{message}</p>}
        </div>
    );
}

function ProductsPage() {
    const [products, setProducts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedCategory, setSelectedCategory] = useState("ALL");

    useEffect(() => {
        async function loadProducts() {
            try {
                const data = await apiGet("/api/v1/products");
                setProducts(data);
            } catch (err) {
                console.error("Błąd pobierania produktów:", err);
            } finally {
                setLoading(false);
            }
        }
        loadProducts();
    }, []);

    const categories = useMemo(() => {
        return ["ALL", ...new Set(products.map((p) => p.category?.name).filter(Boolean))];
    }, [products]);

    const filteredProducts = useMemo(() => {
        if (selectedCategory === "ALL") return products;
        return products.filter((p) => p.category?.name === selectedCategory);
    }, [products, selectedCategory]);

    if (loading) return <p>Ładowanie sklepu...</p>;

    return (
        <div>
            <Navbar />
            <main style={{ padding: "20px" }}>
                <h2>Lista Produktów</h2>

                <div style={{ marginBottom: "20px" }}>
                    <label>Filtruj po kategorii: </label>
                    <select value={selectedCategory} onChange={(e) => setSelectedCategory(e.target.value)}>
                        {categories.map(cat => (
                            <option key={cat} value={cat}>{cat === "ALL" ? "Wszystkie" : cat}</option>
                        ))}
                    </select>
                </div>

                <div style={{ display: "flex", flexWrap: "wrap", gap: "20px" }}>
                    {filteredProducts.map((product) => (
                        <ProductCard key={product.id} product={product} />
                    ))}
                </div>
            </main>
        </div>
    );
}

export default ProductsPage;
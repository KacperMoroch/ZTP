import { useState, useEffect } from "react";
import { apiGet, apiDelete, apiPatch } from "../api/client";
import Navbar from "../components/Navbar";

function CartPage() {
    const [cart, setCart] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    async function loadCart() {
        try {
            const data = await apiGet("/cart");
            setCart(data);
            setError("");
        } catch (err) {
            setError("Nie udało się pobrać koszyka: " + err.message);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadCart();
    }, []);

    async function handleRemove(itemId) {
        try {
            await apiDelete(`/cart/items/${itemId}`);
            await loadCart();
        } catch (err) {
            alert("Błąd podczas usuwania: " + err.message);
        }
    }

    async function handleQuantityChange(itemId, newQuantity) {
        if (newQuantity < 1) return;
        try {
            await apiPatch(`/cart/items/${itemId}`, { quantity: newQuantity });
            await loadCart();
        } catch (err) {
            alert("Błąd podczas zmiany ilości: " + err.message);
        }
    }

    if (loading) return <p>Ładowanie koszyka...</p>;

    return (
        <div>
            <Navbar />
            <main style={{ padding: "20px" }}>
                <h2>Twój Koszyk</h2>
                {error && <p style={{ color: "red" }}>{error}</p>}

                {!cart || !cart.items || cart.items.length === 0 ? (
                    <p>Twój koszyk jest pusty.</p>
                ) : (
                    <div>
                        <table style={{ width: "100%", textAlign: "left", borderCollapse: "collapse" }}>
                            <thead>
                                <tr style={{ borderBottom: "1px solid #ccc" }}>
                                    <th style={{ padding: "10px" }}>Produkt</th>
                                    <th style={{ padding: "10px" }}>Cena jednostkowa</th>
                                    <th style={{ padding: "10px" }}>Ilość</th>
                                    <th style={{ padding: "10px" }}>Razem</th>
                                    <th style={{ padding: "10px" }}>Akcje</th>
                                </tr>
                            </thead>
                            <tbody>
                                {cart.items.map((item) => (
                                    <tr key={item.id} style={{ borderBottom: "1px solid #eee" }}>
                                        <td style={{ padding: "10px" }}>{item.product_name}</td>
                                        <td style={{ padding: "10px" }}>{item.product_price} PLN</td>
                                        <td style={{ padding: "10px" }}>
                                            <div style={{ display: "flex", gap: "5px", alignItems: "center" }}>
                                                <button onClick={() => handleQuantityChange(item.id, item.quantity - 1)}>-</button>
                                                <span>{item.quantity}</span>
                                                <button onClick={() => handleQuantityChange(item.id, item.quantity + 1)}>+</button>
                                            </div>
                                        </td>
                                        <td style={{ padding: "10px" }}>{item.item_total} PLN</td>
                                        <td style={{ padding: "10px" }}>
                                            <button onClick={() => handleRemove(item.id)} style={{ color: "red" }}>Usuń</button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>

                        <h3 style={{ marginTop: "20px", textAlign: "right" }}>
                            Suma całkowita: {cart.total_price} PLN
                        </h3>
                    </div>
                )}
            </main>
        </div>
    );
}

export default CartPage;
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiGet } from "../api/client";
import Navbar from "../components/Navbar";
import StatusBadge from "../components/StatusBadge";
import useCurrentUser from "../hooks/useCurrentUser";

function OrdersPage() {
    const { authLoading, authError } = useCurrentUser();
    const [orders, setOrders] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadOrders() {
            try {
                const data = await apiGet("/orders");
                setOrders(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        if (!authLoading && !authError) {
            loadOrders();
        }
    }, [authLoading, authError]);

    if (authLoading) return <p>Sprawdzanie sesji...</p>;
    if (authError) return null;

    return (
        <div>
            <Navbar />
            <main style={{ padding: "20px" }}>
                <h2>Historia Zamówień</h2>

                {loading && <p>Ładowanie historii...</p>}
                {error && <p style={{ color: "red" }}>{error}</p>}

                {!loading && !error && orders.length === 0 && (
                    <div style={{ padding: "20px", border: "1px dashed #ccc", textAlign: "center" }}>
                        <p>Nie masz jeszcze żadnych zamówień.</p>
                        <Link to="/products">Przejdź do sklepu</Link>
                    </div>
                )}

                {!loading && !error && orders.length > 0 && (
                    <div style={{ display: "flex", flexDirection: "column", gap: "15px" }}>
                        {orders.map((order) => (
                            <div key={order.id} style={{ border: "1px solid #ccc", padding: "15px", borderRadius: "8px", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                                <div>
                                    <strong>{order.order_number || `Zamówienie #${order.id}`}</strong>
                                    <p style={{ margin: "5px 0" }}>Kwota: {order.total_amount || order.total_price} PLN</p>
                                </div>

                                <div style={{ display: "flex", gap: "15px", alignItems: "center" }}>
                                    <StatusBadge status={order.status} />
                                    <Link to={`/orders/${order.id}`} style={{ textDecoration: "none", color: "blue" }}>
                                        Szczegóły ➔
                                    </Link>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </main>
        </div>
    );
}

export default OrdersPage;
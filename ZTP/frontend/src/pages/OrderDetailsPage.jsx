import { useEffect, useState, useCallback } from "react";
import { useParams, Link } from "react-router-dom";
import { apiGet, apiRequest } from "../api/client";
import Navbar from "../components/Navbar";
import StatusBadge from "../components/StatusBadge";
import useCurrentUser from "../hooks/useCurrentUser";
import { toast } from "react-toastify";

import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";

function OrderDetailsPage() {
    const { orderId } = useParams();
    const { authLoading, authError } = useCurrentUser();

    const [order, setOrder] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const [completeLoading, setCompleteLoading] = useState(false);
    const [cancelLoading, setCancelLoading] = useState(false);

    const loadOrderDetails = useCallback(async () => {
        try {
            const data = await apiGet(`/orders/${orderId}`);
            setOrder(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }, [orderId]);

    useEffect(() => {
        if (!authLoading && !authError) {
            loadOrderDetails();
        }
    }, [authLoading, authError, loadOrderDetails]);

    async function handleCompleteOrder() {
        setError("");
        setCompleteLoading(true);

        try {
            await apiRequest(`/orders/${orderId}/complete`, {
                method: "POST",
                headers: {
                    "Idempotency-Key": crypto.randomUUID(),
                },
            });

            toast.success("Zamówienie zostało pomyślnie zakończone.");
            await loadOrderDetails();
        } catch (err) {
            setError(err.message);
            toast.error(err.message);
        } finally {
            setCompleteLoading(false);
        }
    }

    async function handleCancelOrder() {
        const confirmed = window.confirm("Czy na pewno chcesz anulować to zamówienie?");
        if (!confirmed) return;

        setError("");
        setCancelLoading(true);

        try {
            await apiRequest(`/orders/${orderId}/cancel`, { method: "POST" });
            toast.success("Zamówienie zostało anulowane.");
            await loadOrderDetails();
        } catch (err) {
            setError(err.message);
            toast.error(err.message);
        } finally {
            setCancelLoading(false);
        }
    }

    if (authLoading) return <p>Sprawdzanie sesji...</p>;
    if (authError) return null;

    return (
        <div>
            <Navbar />
            <main style={{ padding: "20px", maxWidth: "800px" }}>
                <Link to="/orders" style={{ textDecoration: "none", color: "blue", display: "inline-block", marginBottom: "20px" }}>
                    ⬅ Powrót do listy zamówień
                </Link>

                {loading && <LoadingState message="Ładowanie szczegółów..." />}
                {error && <ErrorState message={error} />}

                {!loading && !error && order && (
                    <div style={{ marginTop: "10px" }}>
                        <h2>Szczegóły: {order.order_number || `Zamówienie #${order.id}`}</h2>
                        <div style={{ marginBottom: "20px" }}>
                            <StatusBadge status={order.status} />
                        </div>

                        <p>Suma całkowita: <strong>{order.total_amount || order.total_price} PLN</strong></p>

                        <h3>Produkty w zamówieniu:</h3>
                        <table style={{ width: "100%", textAlign: "left", borderCollapse: "collapse", marginBottom: "30px" }}>
                            <thead>
                                <tr style={{ borderBottom: "1px solid #ccc" }}>
                                    <th style={{ padding: "10px" }}>Produkt</th>
                                    <th style={{ padding: "10px" }}>Cena szt.</th>
                                    <th style={{ padding: "10px" }}>Ilość</th>
                                    <th style={{ padding: "10px" }}>Razem</th>
                                </tr>
                            </thead>
                            <tbody>
                                {order.items.map(item => (
                                    <tr key={item.id} style={{ borderBottom: "1px solid #eee" }}>
                                        <td style={{ padding: "10px" }}>{item.product_name}</td>
                                        <td style={{ padding: "10px" }}>{item.product_price} PLN</td>
                                        <td style={{ padding: "10px" }}>{item.quantity}</td>
                                        <td style={{ padding: "10px" }}>{item.item_total} PLN</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>

                        <div style={{ padding: "20px", border: "1px solid #ccc", borderRadius: "8px", backgroundColor: "#f9f9f9" }}>
                            {order.status === "PENDING" ? (
                                <div>
                                    <p style={{ margin: "0 0 15px 0" }}>To zamówienie oczekuje na finalizację.</p>

                                    <div style={{ display: "flex", gap: "10px" }}>
                                        <button
                                            disabled={completeLoading || cancelLoading}
                                            onClick={handleCompleteOrder}
                                            style={{ padding: "10px 20px", backgroundColor: "#28a745", color: "white", border: "none", borderRadius: "5px", cursor: "pointer" }}
                                        >
                                            {completeLoading ? "Zamykanie..." : "Zakończ zamówienie"}
                                        </button>

                                        <button
                                            disabled={completeLoading || cancelLoading}
                                            onClick={handleCancelOrder}
                                            style={{ padding: "10px 20px", backgroundColor: "#dc3545", color: "white", border: "none", borderRadius: "5px", cursor: "pointer" }}
                                        >
                                            {cancelLoading ? "Anulowanie..." : "Anuluj zamówienie"}
                                        </button>
                                    </div>
                                </div>
                            ) : (
                                <p style={{ margin: 0 }}>
                                    Zamówienie ma status <strong>{order.status}</strong> i nie można go modyfikować.
                                </p>
                            )}
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}

export default OrderDetailsPage;
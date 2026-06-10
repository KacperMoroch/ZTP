import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiGet } from "../api/client";
import Navbar from "../components/Navbar";
import StatusBadge from "../components/StatusBadge";
import useCurrentUser from "../hooks/useCurrentUser";

import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import EmptyState from "../components/EmptyState";

function DashboardPage() {
    const { user, authLoading, authError } = useCurrentUser();
    const [summary, setSummary] = useState(null);
    const [summaryLoading, setSummaryLoading] = useState(true);
    const [summaryError, setSummaryError] = useState("");

    useEffect(() => {
        async function loadSummary() {
            try {
                const data = await apiGet("/orders/dashboard/summary");
                setSummary(data);
            } catch (err) {
                setSummaryError(err.message);
            } finally {
                setSummaryLoading(false);
            }
        }

        if (!authLoading && !authError) {
            loadSummary();
        }
    }, [authLoading, authError]);

    if (authLoading) return <p>Sprawdzanie sesji...</p>;
    if (authError) return null;

    return (
        <div>
            <Navbar />
            <main style={{ padding: "20px", maxWidth: "900px", margin: "0 auto" }}>
                <h2>Dashboard</h2>

                {!authLoading && !authError && user && (
                    <div style={{ padding: "20px", marginBottom: "30px", backgroundColor: "#e9ecef", borderRadius: "8px", border: "1px solid #ced4da" }}>
                        <h3 style={{ marginTop: 0 }}>Twoje dane profilowe</h3>
                        <p style={{ margin: "5px 0" }}><strong>ID:</strong> {user.id}</p>
                        <p style={{ margin: "5px 0" }}><strong>Email:</strong> {user.email}</p>
                        <p style={{ margin: "5px 0" }}><strong>Imię i nazwisko:</strong> {user.first_name} {user.last_name}</p>
                    </div>
                )}

                {summaryLoading && <LoadingState message="Ładowanie podsumowania..." />}
                {summaryError && <ErrorState message={summaryError} />}

                {!summaryLoading && !summaryError && summary && (
                    <>
                        <div style={{ display: "flex", gap: "20px", marginBottom: "40px", flexWrap: "wrap" }}>
                            <div style={{ flex: 1, minWidth: "150px", padding: "20px", border: "1px solid #ccc", borderRadius: "8px", textAlign: "center", backgroundColor: "#f8f9fa" }}>
                                <span style={{ display: "block", color: "#6c757d", marginBottom: "10px" }}>Wszystkie</span>
                                <strong style={{ fontSize: "24px" }}>{summary.total_orders}</strong>
                            </div>
                            <div style={{ flex: 1, minWidth: "150px", padding: "20px", border: "1px solid #ccc", borderRadius: "8px", textAlign: "center", backgroundColor: "#fff3cd" }}>
                                <span style={{ display: "block", color: "#856404", marginBottom: "10px" }}>Oczekujące</span>
                                <strong style={{ fontSize: "24px" }}>{summary.pending_orders}</strong>
                            </div>
                            <div style={{ flex: 1, minWidth: "150px", padding: "20px", border: "1px solid #ccc", borderRadius: "8px", textAlign: "center", backgroundColor: "#d4edda" }}>
                                <span style={{ display: "block", color: "#155724", marginBottom: "10px" }}>Zakończone</span>
                                <strong style={{ fontSize: "24px" }}>{summary.completed_orders}</strong>
                            </div>

                            <div style={{ flex: 1, minWidth: "150px", padding: "20px", border: "1px solid #ccc", borderRadius: "8px", textAlign: "center", backgroundColor: "#f8d7da" }}>
                                <span style={{ display: "block", color: "#721c24", marginBottom: "10px" }}>Anulowane</span>
                                <strong style={{ fontSize: "24px" }}>{summary.cancelled_orders}</strong>
                            </div>
                        </div>

                        <div style={{ border: "1px solid #ccc", padding: "20px", borderRadius: "8px" }}>
                            <h3>Ostatnie zamówienia</h3>

                            {!summary.recent_orders || summary.recent_orders.length === 0 ? (
                                <EmptyState
                                    title="Brak ostatnich zamówień."
                                    description="Historia pojawi się, gdy złożysz swoje pierwsze zamówienie."
                                />
                            ) : (
                                <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
                                    {summary.recent_orders.map(order => (
                                        <div key={order.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #eee", paddingBottom: "10px" }}>
                                            <span><strong>#{order.order_number || order.id}</strong> - {order.total_price || order.total_amount} PLN</span>
                                            <div style={{ display: "flex", gap: "15px", alignItems: "center" }}>
                                                <StatusBadge status={order.status} />
                                                <Link to={`/orders/${order.id}`}>Szczegóły</Link>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </>
                )}
            </main>
        </div>
    );
}

export default DashboardPage;
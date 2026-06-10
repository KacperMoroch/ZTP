import { Link, useNavigate } from "react-router-dom";
import { apiPost } from "../api/client";

function Navbar() {
    const navigate = useNavigate();

    async function handleLogout() {
        try {
            await apiPost("/auth/logout", {});
        } catch (err) {
            console.error(err);
        } finally {
            navigate("/login");
        }
    }

    return (
        <nav style={{ padding: "10px 20px", backgroundColor: "#f4f4f4", display: "flex", gap: "20px", alignItems: "center" }}>
            <h3 style={{ margin: 0 }}>Mój Sklep</h3>
            <Link to="/dashboard">Dashboard</Link>
            <Link to="/products">Produkty</Link>
            <Link to="/cart">Koszyk</Link>
            <Link to="/orders">Zamówienia</Link>
            <button onClick={handleLogout} style={{ marginLeft: "auto" }}>Wyloguj</button>
        </nav>
    );
}

export default Navbar;
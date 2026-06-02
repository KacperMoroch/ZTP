import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { apiPost } from "../api/client";

function RegisterPage() {
    const navigate = useNavigate();

    const [formData, setFormData] = useState({
        email: "",
        password: "",
        password_confirmation: "",
        first_name: "",
        last_name: ""
    });

    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    function handleChange(e) {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    }

    async function handleSubmit(event) {
        event.preventDefault();
        setError("");

        if (formData.password !== formData.password_confirmation) {
            setError("Hasła nie są identyczne!");
            return;
        }

        setLoading(true);

        try {
            await apiPost("/auth/register", formData);
            navigate("/login");
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <div style={{ padding: "20px" }}>
            <h2>Rejestracja</h2>
            <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", maxWidth: "300px", gap: "10px" }}>
                <input type="text" name="first_name" value={formData.first_name} onChange={handleChange} placeholder="Imię" required />
                <input type="text" name="last_name" value={formData.last_name} onChange={handleChange} placeholder="Nazwisko" required />
                <input type="email" name="email" value={formData.email} onChange={handleChange} placeholder="Email" required />
                <input type="password" name="password" value={formData.password} onChange={handleChange} placeholder="Hasło" required />

                <input type="password" name="password_confirmation" value={formData.password_confirmation} onChange={handleChange} placeholder="Potwierdź hasło" required />

                <button type="submit" disabled={loading}>Zarejestruj</button>
            </form>
            {error && <p style={{ color: "red" }}>{error}</p>}
            <p>Masz już konto? <Link to="/login">Zaloguj się</Link></p>
        </div>
    );
}

export default RegisterPage;
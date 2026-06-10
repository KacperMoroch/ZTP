import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { apiPost } from "../api/client";
import ErrorState from "../components/ErrorState";

function LoginPage() {
    const navigate = useNavigate();
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    function validateForm() {
        if (!email.trim()) return "Email jest wymagany.";
        const emailRegex = /\S+@\S+\.\S+/;
        if (!emailRegex.test(email)) return "Niepoprawny adres email.";
        if (!password.trim()) return "Hasło jest wymagane.";
        return null;
    }

    async function handleSubmit(event) {
        event.preventDefault();
        setError("");

        const validationError = validateForm();
        if (validationError) {
            setError(validationError);
            return;
        }

        setLoading(true);

        try {
            await apiPost("/auth/login", { email, password });
            navigate("/dashboard");
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <div style={{ padding: "20px" }}>
            <h2>Logowanie</h2>

            {error && <ErrorState message={error} />}

            <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", maxWidth: "300px", gap: "10px", marginTop: "15px" }}>
                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" required />
                <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Hasło" required />
                <button type="submit" disabled={loading}>
                    {loading ? "Logowanie..." : "Zaloguj"}
                </button>
            </form>

            <p style={{ marginTop: "15px" }}>
                Nie masz konta? <Link to="/register">Zarejestruj się</Link>
            </p>
        </div>
    );
}

export default LoginPage;
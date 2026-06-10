import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { apiPost } from "../api/client";
import ErrorState from "../components/ErrorState";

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

    function validateForm() {
        if (!formData.first_name.trim()) return "Imię jest wymagane.";
        if (!formData.last_name.trim()) return "Nazwisko jest wymagane.";
        if (!formData.email.trim()) return "Email jest wymagany.";

        const emailRegex = /\S+@\S+\.\S+/;
        if (!emailRegex.test(formData.email)) {
            return "Niepoprawny adres email.";
        }

        if (formData.password.length < 8) {
            return "Hasło musi mieć co najmniej 8 znaków.";
        }

        if (formData.password !== formData.password_confirmation) {
            return "Hasła nie są identyczne.";
        }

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

            {error && <ErrorState message={error} />}

            <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", maxWidth: "300px", gap: "10px", marginTop: "15px" }}>
                <input type="text" name="first_name" value={formData.first_name} onChange={handleChange} placeholder="Imię" required />
                <input type="text" name="last_name" value={formData.last_name} onChange={handleChange} placeholder="Nazwisko" required />
                <input type="email" name="email" value={formData.email} onChange={handleChange} placeholder="Email" required />
                <input type="password" name="password" value={formData.password} onChange={handleChange} placeholder="Hasło" required />
                <input type="password" name="password_confirmation" value={formData.password_confirmation} onChange={handleChange} placeholder="Potwierdź hasło" required />

                <button type="submit" disabled={loading}>
                    {loading ? "Rejestracja..." : "Zarejestruj"}
                </button>
            </form>

            <p style={{ marginTop: "15px" }}>
                Masz już konto? <Link to="/login">Zaloguj się</Link>
            </p>
        </div>
    );
}

export default RegisterPage;
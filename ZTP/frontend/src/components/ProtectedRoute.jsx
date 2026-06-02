import useCurrentUser from "../hooks/useCurrentUser";

function ProtectedRoute({ children }) {
    const { authLoading, authError } = useCurrentUser();

    if (authLoading) {
        return <p>Sprawdzanie sesji...</p>;
    }

    if (authError) {
        return null;
    }

    return children;
}

export default ProtectedRoute;
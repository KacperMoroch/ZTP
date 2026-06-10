function ErrorState({ message = "Wystąpił błąd." }) {
    return (
        <div style={{ padding: "15px", backgroundColor: "#f8d7da", color: "#721c24", borderRadius: "5px", marginBottom: "15px" }}>
            <p style={{ margin: 0 }}>{message}</p>
        </div>
    );
}
export default ErrorState;
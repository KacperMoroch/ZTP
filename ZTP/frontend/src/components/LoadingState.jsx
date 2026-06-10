function LoadingState({ message = "Ładowanie danych..." }) {
    return (
        <div style={{ padding: "20px", textAlign: "center", color: "#666" }}>
            <p>{message}</p>
        </div>
    );
}
export default LoadingState;
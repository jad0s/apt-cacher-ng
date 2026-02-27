package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"
)

const (
	dataFile      = "data/data.jsonl"
	clientScript  = "scripts/client_script.sh"
	listenAddress = "0.0.0.0:5001"
)

func getHandler(w http.ResponseWriter, r *http.Request) {
	http.ServeFile(w, r, clientScript)
}

func postHandler(w http.ResponseWriter, r *http.Request) {
	body, err := io.ReadAll(r.Body)
	if err != nil {
		http.Error(w, "cannot read body", http.StatusBadRequest)
		return
	}

	var data map[string]interface{}
	if err := json.Unmarshal(body, &data); err != nil {
		http.Error(w, "invalid JSON", http.StatusBadRequest)
		return
	}

	data["received_at"] = time.Now().UTC().Format(time.RFC3339)

	file, err := os.OpenFile(dataFile, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		http.Error(w, "cannot open data file", http.StatusInternalServerError)
		return
	}
	defer file.Close()

	jsonBytes, _ := json.Marshal(data)
	file.Write(jsonBytes)
	file.Write([]byte("\n"))

	w.Header().Set("Content-Type", "application/json")
	w.Write([]byte(`{"status":"ok"}`))
}

func main() {
	http.HandleFunc("/get", getHandler)
	http.HandleFunc("/post", postHandler)

	fmt.Println("Server running on", listenAddress)
	if err := http.ListenAndServe(listenAddress, nil); err != nil {
		fmt.Println("Server error:", err)
	}
}

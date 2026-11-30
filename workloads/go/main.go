package main

import (
	"encoding/json"
	"fmt"
)

func main() {
	report := struct {
		Language string `json:"language"`
		Value    int    `json:"value"`
	}{Language: "Go", Value: 42}
	data, err := json.Marshal(report)
	if err != nil {
		panic(err)
	}
	fmt.Println(string(data))
}

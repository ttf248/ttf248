package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
)

type Photo struct {
	ID       string  `json:"id"`
	Incoming *string `json:"incoming"`
	Kind     string  `json:"prior_kind"`
	UTC      *string `json:"prior_utc"`
}

func merge(p Photo, freezeAll bool) Photo {
	if p.Incoming == nil {
		return p
	}
	if p.UTC != nil && (p.Kind == "manual" || freezeAll) {
		return p
	}
	p.UTC = p.Incoming
	p.Kind = "auto"
	return p
}

func main() {
	freezeAll := flag.Bool("freeze-all", false, "preserve every existing timestamp")
	flag.Parse()
	var photos []Photo
	if err := json.NewDecoder(os.Stdin).Decode(&photos); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	for i, photo := range photos {
		photos[i] = merge(photo, *freezeAll)
	}
	if err := json.NewEncoder(os.Stdout).Encode(photos); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

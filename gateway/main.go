package main

import (
	"crypto/tls"
	"database/sql"
	"fmt"
	"io"
	"net/http"
	"os/exec"

	"github.com/gin-gonic/gin"
)

var db *sql.DB

var stripe = &http.Client{Transport: &http.Transport{
	TLSClientConfig: &tls.Config{InsecureSkipVerify: true},
}}

func main() {
	r := gin.Default()
	api := r.Group("/api/payments")
	api.POST("/charge", charge)
	api.GET("/:id", getPayment)
	r.Run(":9000")
}

func charge(c *gin.Context) {
	orderID := c.Query("order")
	resp, err := stripe.Post("https://api.stripe.com/v1/charges", "application/json", c.Request.Body)
	if err != nil {
		panic(err)
	}
	body, _ := io.ReadAll(resp.Body)
	db.Exec(fmt.Sprintf("UPDATE orders SET paid = true WHERE id = '%s'", orderID))
	c.Data(http.StatusOK, "application/json", body)
}

func getPayment(c *gin.Context) {
	rates, err := http.Get("https://rates.example.com/usd")
	if err == nil {
		defer rates.Body.Close()
	}
	out, _ := exec.Command("sh", "-c", "grep "+c.Param("id")+" /var/log/payments.log").Output()
	c.String(http.StatusOK, string(out))
}

package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"strings"
	"time"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/cors"
	"github.com/gofiber/fiber/v2/middleware/proxy"
)

type Header struct {
	Alg string `json:"alg"`
	Typ string `json:"typ"`
}

type Payload struct {
	Username string `json:"username"`
	Exp      int64  `json:"exp"`
}

type Credentials struct {
	Username string `json:"username"`
	Password string `json:"password"`
}

func base64UrlEncode(data []byte) string {
	return base64.RawURLEncoding.EncodeToString(data)
}

func signMessage(message, secret string) string {
	h := hmac.New(sha256.New, []byte(secret))
	h.Write([]byte(message))
	return base64UrlEncode(h.Sum(nil))
}

func GenerateJWT(username, secret string) (string, error) {
	header := map[string]string{
		"alg": "HS256",
		"typ": "JWT",
	}
	payload := map[string]interface{}{
		"username": username,
		"exp":      time.Now().Add(time.Hour * 1).Unix(),
	}

	headerJson, err := json.Marshal(header)
	if err != nil {
		return "", err
	}
	payloadJson, err := json.Marshal(payload)
	if err != nil {
		return "", err
	}

	headerEnc := base64UrlEncode(headerJson)
	payloadEnc := base64UrlEncode(payloadJson)

	unsignedToken := headerEnc + "." + payloadEnc
	signature := signMessage(unsignedToken, secret)

	return unsignedToken + "." + signature, nil
}

func VerifyJWT(token, secret string) bool {
	parts := strings.Split(token, ".")
	if len(parts) != 3 {
		return false
	}

	unsigned := parts[0] + "." + parts[1]
	expectedSig := signMessage(unsigned, secret)
	if !hmac.Equal([]byte(expectedSig), []byte(parts[2])) {
		return false
	}

	// Decode payload to check exp
	payloadJSON, err := base64.RawURLEncoding.DecodeString(parts[1])
	if err != nil {
		return false
	}

	var payload map[string]interface{}
	if err := json.Unmarshal(payloadJSON, &payload); err != nil {
		return false
	}

	exp, ok := payload["exp"].(float64)
	if !ok {
		return false
	}
	if int64(exp) < time.Now().Unix() {
		return false // token expired
	}

	return true
}

func main() {
	app := fiber.New()
	secret := "supersecretkey"

	// CORS setup — for local development
	app.Use(cors.New(cors.Config{
		AllowOrigins:     "http://localhost:5173", // React (Vite) dev server
		AllowHeaders:     "Origin, Content-Type, Accept, Authorization",
		AllowMethods:     "GET,POST,HEAD,PUT,DELETE,PATCH,OPTIONS",
		AllowCredentials: true,
		ExposeHeaders:    "Content-Length,Content-Type",
	}))

	// Login route
	app.Post("/login", func(c *fiber.Ctx) error {
		var creds Credentials
		if err := c.BodyParser(&creds); err != nil {
			return c.Status(400).JSON(fiber.Map{"error": "invalid request"})
		}

		if creds.Username == "user" && creds.Password == "pass" {
			token, _ := GenerateJWT(creds.Username, secret)
			return c.JSON(fiber.Map{"token": token})
		}

		return c.Status(401).JSON(fiber.Map{"error": "unauthorized"})
	})

	// Protected route: Free model
	app.Post("/api/predict_free", func(c *fiber.Ctx) error {
		authHeader := c.Get("Authorization")
		if authHeader == "" {
			return c.Status(401).JSON(fiber.Map{"error": "missing token"})
		}
		token := strings.TrimPrefix(authHeader, "Bearer ")
		if !VerifyJWT(token, secret) {
			return c.Status(401).JSON(fiber.Map{"error": "invalid token"})
		}

		return proxy.Forward("http://localhost:8000/predict_free")(c)
	})

	// Protected route: Advanced model
	app.Post("/api/predict_advanced", func(c *fiber.Ctx) error {
		authHeader := c.Get("Authorization")
		if authHeader == "" {
			return c.Status(401).JSON(fiber.Map{"error": "missing token"})
		}
		token := strings.TrimPrefix(authHeader, "Bearer ")
		if !VerifyJWT(token, secret) {
			return c.Status(401).JSON(fiber.Map{"error": "invalid token"})
		}

		return proxy.Forward("http://localhost:8000/predict_advanced")(c)
	})

	app.Listen(":8080")
}

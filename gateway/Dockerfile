FROM golang:1.21 AS build
WORKDIR /src
COPY . .
RUN go build -o /gateway .

FROM debian:latest
COPY --from=build /gateway /gateway
ENTRYPOINT ["/gateway"]

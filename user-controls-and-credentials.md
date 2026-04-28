# created a superuser at docker container

```code
    username: superuser
    password: netwatch
```
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
-H "Content-Type: application/json" \
-d '{"username": "superuser", "password": "netwatch"}'
{"token":"47fec9ddf9fe46ebe9f51851d779ff19167fcfef","user_id":1,"username":"superuser","role":true}

# Fire the alert
```
curl -X POST http://127.0.0.1:8000/api/threats/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token 47fec9ddf9fe46ebe9f51851d779ff19167fcfef" \
  -d '{
    "source_ip": "10.10.10.5",
    "destination_ip": "192.168.1.1",
    "source_port": 4444,
    "destination_port": 22,
    "protocol": "TCP",
    "threat_type": "Reverse Shell Attempt",
    "severity": "CRITICAL",
    "description": "Outbound connection on port 4444 to internal SSH server."
  }'
```

curl -X POST http://127.0.0.1:8000/api/scans/launch/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token 47fec9ddf9fe46ebe9f51851d779ff19167fcfef" \
  -d '{"target": "127.0.0.1"}'
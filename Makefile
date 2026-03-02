.PHONY: up down logs ps rebuild reset-db

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

ps:
	docker compose ps

rebuild:
	docker compose build --no-cache

reset-db:
	docker compose down -v
	docker compose up -d --build

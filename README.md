docker compose -f docker-compose-dev.yml up -d --build
docker compose -f docker-compose-dev.yml restart web
docker compose -f docker-compose-dev.yml up --build
docker compose -f docker-compose-dev.yml ps
 docker-compose -f docker-compose-dev.yml down -v-
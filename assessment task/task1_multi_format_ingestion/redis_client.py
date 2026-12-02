
import os
import redis


def get_redis_client():
    redis_url = os.getenv("REDIS_URL")

    if not redis_url:
        raise RuntimeError(
            "REDIS_URL environment variable is not configured."
        )

    client = redis.Redis.from_url(
        redis_url,
        decode_responses=True,
        socket_connect_timeout=10,
        socket_timeout=10
    )

    return client


if __name__ == "__main__":
    try:
        client = get_redis_client()

        if client.ping():
            print("Redis connection: SUCCESS")

    except Exception as error:
        print("Redis connection: FAILED")
        print("Error:", error)

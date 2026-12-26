from locust import HttpUser, task, between


class RevoShopUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(3)
    def list_products(self):
        self.client.get("/products")

    @task(2)
    def list_categories(self):
        self.client.get("/categories")

    @task(1)
    def list_orders(self):
        self.client.get("/orders")

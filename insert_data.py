from models import Customer, Category, Manufacturer, Store, Product, ProductStore, PurchaseProduct, Purchase, HistoryPrice, Delivery
from generate_fake_data import GenerateFakeData
import random
import datetime
class InsertData:
    def __init__(self, generator: GenerateFakeData):
        self.gen = generator

    def create_categories(self):
        return [Category(category_name=name) for name in self.gen.categories_names]
    def create_manufactures(self):
        return [Manufacturer(manufacturer_name=name)for name in self.gen.manufacturers]
    def create_store(self):
        name = self.gen.get_store_name()
        store_address = self.gen.get_address()

        return Store(store_address=store_address,store_name=name)
    def create_customer(self):
        fn,ln,md = self.gen.get_fullname()
        address = self.gen.get_address()
        discount = self.gen.get_discount()
        return Customer(first_name=fn,last_name=ln,middle_name=md,customer_address=address,discount=discount)

    def create_product(self):
        man_id, cat_id, color, size, name = self.gen.get_product()
        return Product(
            manufacturer_id=man_id,
            category_id=cat_id,
            product_color=color,
            product_size=size,
            product_name=name
        )

    def create_product_store(self,count_products,count_stores,num_records = 1000):
        product_stores = []
        max_possible = count_stores * count_products
        if num_records > max_possible:
            print(f'Num of records that you want to insert more than possible: {max_possible}. So num_records will {max_possible}')
            num_records = max_possible

        existing_pairs = set()
        for _ in range(num_records):
            attempts = 0
            while attempts < 500:
                pr_id, st_id, price, count = self.gen.get_product_store(count_products, count_stores)
                pair = (pr_id, st_id)
                if pair not in existing_pairs:
                    existing_pairs.add(pair)
                    product_store = ProductStore(
                        product_id=pr_id,
                        store_id=st_id,
                        current_price=price,
                        product_count=count
                    )
                    product_stores.append(product_store)
                    break

                attempts += 1
        return product_stores

    def create_purchase(self, customers, stores, target):
        stores_by_city = self._group_stores_by_city(stores)
        purchases = []

        customer_index = 0
        while len(purchases) < target:
            customer = customers[customer_index % len(customers)]
            customer_index += 1

            is_unusual = random.randint(1, 100) >= 90

            if is_unusual:
                date, customer_id, store_id = self.gen.get_purchase(len(customers), len(stores))
                store_city = self._extract_city(self._get_store_by_id(stores, store_id).store_address)
                customer_city = self._extract_city(customer.customer_address)

                if store_city != customer_city:
                    purchase = Purchase(
                        purchase_date=date,
                        customer_id=customer.customer_id,
                        store_id=store_id
                    )
                    purchases.append(purchase)
            else:
                # Обычная покупка в своем городе
                customer_city = self._extract_city(customer.customer_address)
                stores_in_city = stores_by_city.get(customer_city, [])

                if stores_in_city:
                    store = random.choice(stores_in_city)
                    date = self.gen.get_date()
                    purchase = Purchase(
                        purchase_date=date,
                        customer_id=customer.customer_id,
                        store_id=store.store_id
                    )
                    purchases.append(purchase)

        return purchases

    def create_purchases_product(self, purchases, product_stores, customers):
        purchase_products = []
        customer_by_id = self._build_customers_dict(customers)
        product_stores_by_store = self._build_product_stores_by_store(product_stores)

        virtual_stock = {(ps.product_id, ps.store_id): ps.product_count for ps in product_stores}

        for purchase in purchases:
            store_id = purchase.store_id
            customer = customer_by_id.get(purchase.customer_id)
            if not customer:
                continue

            available_in_store = product_stores_by_store.get(store_id, [])

            valid_products = [
                ps for ps in available_in_store
                if virtual_stock[(ps.product_id, ps.store_id)] > 0
            ]

            if not valid_products:
                continue

            num_items = random.randint(1, min(5, len(valid_products)))
            chosen_products = random.sample(valid_products, num_items)

            for ps in chosen_products:
                key = (ps.product_id, ps.store_id)
                current_virtual_stock = virtual_stock[key]

                max_quantity = min(current_virtual_stock, 5)
                if max_quantity <= 0:
                    continue

                quantity = random.randint(1, max_quantity)

                virtual_stock[key] -= quantity

                purchase_product = PurchaseProduct(
                    purchase_id=purchase.purchase_id,
                    product_id=ps.product_id,
                    product_count=quantity
                )
                purchase_products.append(purchase_product)

        return purchase_products


    def create_delivery(self,purchases, customers, stores):
        deliveries = []
        for purchase in purchases:
            customer:Customer = self._get_customer_by_id(customers,purchase.customer_id)
            store:Store = self._get_store_by_id(stores,purchase.store_id)

            if not customer or not store:
                continue

            city_customer = self._extract_city(customer.customer_address)
            city_store = self._extract_city(store.store_address)

            if city_customer == city_store:
                continue

            delivery_date = self.gen.get_date_delivery(purchase.purchase_date)
            delivery = Delivery(
                purchase_id = purchase.purchase_id,
                delivery_date = delivery_date
            )
            deliveries.append(delivery)
        return deliveries

    def create_history_price(self, product_stores, num_records=1000):
        history_prices = []

        start_date = datetime.datetime(2015, 1, 1, 0, 0, 0, 0)

        last_date_by_key = {}
        last_price_by_key = {}
        initial_price_by_key = {}


        for ps in product_stores:
            key = (ps.product_id, ps.store_id)

            initial_price = ps.current_price

            history_prices.append(HistoryPrice(
                date_price_change=start_date,
                new_price=initial_price,
                product_id=ps.product_id,
                store_id=ps.store_id
            ))

            last_date_by_key[key] = start_date
            last_price_by_key[key] = initial_price
            initial_price_by_key[key] = initial_price

        num_clear_records = num_records - len(product_stores)
        if num_clear_records <= 0:
            return history_prices[:num_records]

        for _ in range(num_clear_records):
            ps = random.choice(product_stores)
            key = (ps.product_id, ps.store_id)

            last_date = last_date_by_key[key]
            last_price = last_price_by_key[key]
            initial_price = initial_price_by_key[key]

            new_date = self.gen.get_date_hmsm(last_date)

            base_change = round(random.uniform(10, ps.current_price / 10), 2)

            price_change_ratio = (initial_price - last_price) / initial_price
            up_price = random.randint(0, 100)

            if price_change_ratio >= 0:
                if up_price < 80:
                    new_price = last_price + base_change
                else:
                    new_price = last_price - base_change
            else:
                if up_price < 50:
                    new_price = last_price + base_change
                else:
                    new_price = last_price - base_change

            new_price = max(2000.00,round(new_price,2))


            history_prices.append(HistoryPrice(
                date_price_change=new_date,
                new_price=new_price,
                product_id=ps.product_id,
                store_id=ps.store_id
            ))

            last_date_by_key[key] = new_date
            last_price_by_key[key] = new_price


        history_prices.sort(key=lambda x: x.date_price_change)

        return history_prices

    def _build_customers_dict(self,customers):
        return {c.customer_id: c for c in customers}

    def _build_product_stores_by_store(self,product_stores):
        by_store = {}
        for ps in product_stores:
            by_store.setdefault(ps.store_id, []).append(ps)
        return by_store

    def _build_stores_dict(self,stores):
        return {s.store_id: s for s in stores}
    def _extract_city(self,address):
        return address.split(',')[0].strip()

    def _group_stores_by_city(self,stores):
        stores_by_city = {}
        for store in stores:
            city = self._extract_city(store.store_address)
            stores_by_city.setdefault(city,[]).append(store)
        return stores_by_city

    def _group_products_by_store(self,product_stores):
        products_by_store = {}
        for ps in product_stores:
            products_by_store.setdefault(ps.store_id, []).append(ps)
        return products_by_store

    def _get_customer_by_id(self, customers, customer_id):
        for customer in customers:
            if customer.customer_id == customer_id:
                return customer
        return None

    def _get_store_by_id(self, stores, store_id):
        for store in stores:
            if store.store_id == store_id:
                return store
        return None




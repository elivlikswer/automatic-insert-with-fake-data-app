import random
from pathlib import Path
import json
rand = random
root = Path('data_fake/')
import datetime
from datetime import timedelta


class GenerateFakeData():
    def __init__(self):
        with open(root / 'cities.json', 'r', encoding='utf-8') as f:
            self.cities = json.load(f)['cities']

        with open(root / 'streets.json', 'r', encoding='utf-8') as f:
            self.streets = json.load(f)['streets']

        with open(root / 'male-names.json', 'r', encoding='utf-8') as f:
            self.male_names = json.load(f)

        with open(root / 'female-names.json', 'r', encoding='utf-8') as f:
            self.female_names = json.load(f)

        with open(root / 'manufacturer.json','r',encoding='utf-8') as f:
            self.manufacturers = json.load(f)['manufactures']

        with open(root / 'categories.json', 'r', encoding='utf-8') as f:
            self.categories = json.load(f)['categories']
            self.categories_names = [category_object['name'] for category_object in self.categories]

        with open(root / 'store_names.json', 'r', encoding='utf-8') as f:
            self.store_names = json.load(f)['store_names']

        with open(root / 'products.json', 'r', encoding='utf-8') as f:
            self.products = json.load(f)

        with open(root / 'colors.json', 'r', encoding='utf-8') as f:
            self.colors = json.load(f)['colors']



    def get_address(self):
        return f'{rand.choice(self.cities)}, {rand.choice(self.streets)}, д.{rand.randint(1, 200)}'

    def get_fullname(self):
        current_name = rand.choice([self.male_names,self.female_names])
        f_n = rand.choice(current_name['first_name'])
        l_n = rand.choice(current_name['last_name'])
        m_n = rand.choice(current_name['middle_name'])
        return f_n,l_n,m_n

    def get_discount(self):
        return rand.randint(0,50)

    def get_date_hmsm(self,start_date=datetime.datetime(2015,1,1,0,0,0,0)):
        random_days = rand.randint(30,360)
        date_hmsm = start_date + timedelta(days=random_days, hours=rand.randint(0, 23), minutes=rand.randint(0, 59),
                               seconds=rand.randint(0, 59), microseconds=rand.randint(0, 999999))
        return date_hmsm
    def get_date(self):
        start_date = datetime.date(2015,1,1)

        random_days = rand.randint(0,3650)

        date = start_date + timedelta(days=random_days)

        return date

    def get_store_name(self):
        return rand.choice(self.store_names)
    def get_product(self):

        category_index = rand.randint(0,len(self.categories)-1)

        manufacturer_index = rand.randint(0,len(self.manufacturers)-1)

        id_manufacturer = manufacturer_index + 1

        id_category = category_index + 1

        color = rand.choice(self.colors)
        product_size = self.categories[category_index]['size']
        model_list = self.products[str(category_index)]

        curr_model = rand.choice(model_list)

        product_name = self._generate_product_name(curr_model)

        return (id_manufacturer,id_category,color,product_size,product_name)


    def get_date_delivery(self,purchase_date):
        return purchase_date + timedelta(days=rand.randint(1,15))

    def get_product_store(self,count_products,count_stores):

        product_id = rand.randint(1,count_products)
        store_id = rand.randint(1,count_stores)
        current_price = round(rand.uniform(3999,124999),2)
        product_count = rand.randint(10,150)

        return (product_id,store_id,current_price,product_count)

    def get_purchase(self,count_customers,count_stores):
        store_id = rand.randint(1, count_stores)
        customer_id = rand.randint(1, count_customers)
        date = self.get_date()
        return (date,customer_id,store_id)


    def _generate_product_name(self,product_name):
        any_latter= rand.choice('abcdefgeklprost')
        any_middle_name = rand.choice(['Infinity', 'Space', 'Galaxy', 'Star', 'New', 'Perfection', 'Generation', 'AI', 'Speed',
                           'Super', 'Powerful', 'Ultra', 'Giga','Maximum','Noway','Way','Hard','Middle','Medium','Easy','World','Technology'])
        any_num = rand.randint(1, 10)

        any_year = rand.choice([2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025])

        variation = rand.randint(0, 10)

        if variation == 0:
            product_name = f'{product_name} {any_latter.upper()}'
        elif variation == 1:
            product_name = f'{product_name} {any_num}{any_latter}'
        elif variation == 2:
            product_name = f'{product_name} {any_middle_name} {any_num}{any_latter}'
        elif variation == 3:
            product_name = f'{product_name} {any_middle_name} {any_num}'
        elif variation == 4:
            product_name = f'{product_name} {any_middle_name}'
        elif variation == 5:
            product_name = f'{product_name} {any_middle_name} {any_latter.upper()}'
        elif variation == 6:
            product_name = f'{product_name} {any_latter.upper()} {any_year}'
        elif variation == 7:
            product_name = f'{product_name} {any_num}{any_latter} {any_year}'
        elif variation == 8:
            product_name = f'{product_name} {any_middle_name} {any_num}{any_latter} {any_year}'
        elif variation == 9:
            product_name = f'{product_name} {any_middle_name} {any_num} {any_year}'
        else:
            product_name = f'{product_name} {any_num} {any_year}'

        return product_name






from database import SessionLocal
import sys
from common import config_logging
import logging
from generate_fake_data import GenerateFakeData
from insert_data import InsertData

logger = logging.getLogger(__name__)


def main():

    config_logging(level=logging.INFO)

    data_tool = GenerateFakeData()
    inserter = InsertData(data_tool)

    with SessionLocal() as session:
        logger.info('Connecting to data base.')
        try:
            logger.info('Creating customers.')
            count_customers = 7500
            customers = [inserter.create_customer() for _ in range(count_customers)]
            logging.info('%s customers have been created',len(customers))
            session.add_all(customers)
            session.flush()

            logger.info('Creating categories.')
            categories = inserter.create_categories()
            logging.info('%s categories have been created',len(categories))
            session.add_all(categories)
            session.flush()

            logger.info('Creating manufactures.')
            manufactures = inserter.create_manufactures()
            logging.info('%s manufactures have been created', len(manufactures))
            session.add_all(manufactures)
            session.flush()

            logger.info('Creating stores.')
            count_stores = 250
            stores = [inserter.create_store() for _ in range(count_stores)]
            logging.info('%s stores have been created', len(stores))
            session.add_all(stores)
            session.flush()

            logger.info('Creating products')
            count_products = 5500
            products = [inserter.create_product() for _ in range(count_products)]
            logging.info('%s products have been created',len(products))
            session.add_all(products)
            session.flush()



            logger.info('Flush completed, IDs assigned.')


            logger.info('Creating product_store')
            product_stores = inserter.create_product_store(count_products,count_stores,50000)
            logging.info('%s product_stores have been created', len(product_stores))
            session.add_all(product_stores)
            session.flush()


            logger.info('History Prices')
            count_hp = 250000
            history_prices = inserter.create_history_price(product_stores,count_hp)
            logging.info('%s hps have been created', len(history_prices))
            session.add_all(history_prices)
            session.flush()

            session.commit()
            logger.info('All data for part 1 committed successfully!')
            logger.info('Go to part 2.')


            logger.info('Creating purchases')
            count_purchases = 100000
            purchases = inserter.create_purchase(customers, stores, count_purchases)
            logging.info('%s purchases have been created', len(purchases))

            session.add_all(purchases)
            session.flush()

            logger.info('Creating purchase products')
            purchase_products = inserter.create_purchases_product(purchases, product_stores, customers)
            logger.info('%s purchase products created', len(purchase_products))
            session.add_all(purchase_products)
            session.flush()

            logger.info('Creating deliveries')
            deliveries = inserter.create_delivery(purchases, customers, stores)
            logger.info('%s deliveries created', len(deliveries))
            session.add_all(deliveries)
            session.flush()



            session.commit()
            logger.info('All data committed successfully!')
        except Exception as e:
            session.rollback()
            logger.error('Error: %s',e)
            sys.exit(1)


if __name__ == '__main__':
    main()
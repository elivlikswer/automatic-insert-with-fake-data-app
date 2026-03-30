from typing import Optional
import datetime
import decimal

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKeyConstraint, Integer, Numeric, PrimaryKeyConstraint, String, Text, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = 'category'
    __table_args__ = (
        PrimaryKeyConstraint('category_id', name='category_pkey'),
    )

    category_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_name: Mapped[Optional[str]] = mapped_column(String(100))

    product: Mapped[list['Product']] = relationship('Product', back_populates='category')


class Customer(Base):
    __tablename__ = 'customer'
    __table_args__ = (
        CheckConstraint('discount >= 0::numeric AND discount <= 100::numeric', name='customer_discount_check'),
        PrimaryKeyConstraint('customer_id', name='customer_pkey')
    )

    customer_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    middle_name: Mapped[Optional[str]] = mapped_column(String(100))
    customer_address: Mapped[Optional[str]] = mapped_column(Text)
    discount: Mapped[Optional[decimal.Decimal]] = mapped_column(Numeric, server_default=text('0'))

    purchase: Mapped[list['Purchase']] = relationship('Purchase', back_populates='customer')


class Manufacturer(Base):
    __tablename__ = 'manufacturer'
    __table_args__ = (
        PrimaryKeyConstraint('manufacturer_id', name='manufacturer_pkey'),
    )

    manufacturer_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    manufacturer_name: Mapped[Optional[str]] = mapped_column(String(100))

    product: Mapped[list['Product']] = relationship('Product', back_populates='manufacturer')


class Store(Base):
    __tablename__ = 'store'
    __table_args__ = (
        PrimaryKeyConstraint('store_id', name='store_pkey'),
    )

    store_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    store_address: Mapped[Optional[str]] = mapped_column(Text)
    store_name: Mapped[Optional[str]] = mapped_column(String(100))

    purchase: Mapped[list['Purchase']] = relationship('Purchase', back_populates='store')
    history_price: Mapped[list['HistoryPrice']] = relationship('HistoryPrice', back_populates='store')
    product_store: Mapped[list['ProductStore']] = relationship('ProductStore', back_populates='store')


class Product(Base):
    __tablename__ = 'product'
    __table_args__ = (
        CheckConstraint('product_size > 0', name='product_product_size_check'),
        ForeignKeyConstraint(['category_id'], ['category.category_id'], ondelete='CASCADE', name='product_fk_category'),
        ForeignKeyConstraint(['manufacturer_id'], ['manufacturer.manufacturer_id'], ondelete='RESTRICT', name='product_fk_manufacturer'),
        PrimaryKeyConstraint('product_id', name='product_pkey')
    )

    product_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    manufacturer_id: Mapped[int] = mapped_column(Integer, nullable=False)
    category_id: Mapped[int] = mapped_column(Integer, nullable=False)
    product_name: Mapped[Optional[str]] = mapped_column(String(100))
    product_color: Mapped[Optional[str]] = mapped_column(String(100))
    product_size: Mapped[Optional[int]] = mapped_column(Integer)

    category: Mapped['Category'] = relationship('Category', back_populates='product')
    manufacturer: Mapped['Manufacturer'] = relationship('Manufacturer', back_populates='product')
    history_price: Mapped[list['HistoryPrice']] = relationship('HistoryPrice', back_populates='product')
    product_store: Mapped[list['ProductStore']] = relationship('ProductStore', back_populates='product')
    purchase_product: Mapped[list['PurchaseProduct']] = relationship('PurchaseProduct', back_populates='product')


class Purchase(Base):
    __tablename__ = 'purchase'
    __table_args__ = (
        ForeignKeyConstraint(['customer_id'], ['customer.customer_id'], ondelete='CASCADE', name='purchase_fk_customer'),
        ForeignKeyConstraint(['store_id'], ['store.store_id'], ondelete='RESTRICT', name='purchase_fk_store'),
        PrimaryKeyConstraint('purchase_id', name='purchase_pkey')
    )

    purchase_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    purchase_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    customer_id: Mapped[int] = mapped_column(Integer, nullable=False)
    store_id: Mapped[int] = mapped_column(Integer, nullable=False)

    customer: Mapped['Customer'] = relationship('Customer', back_populates='purchase')
    store: Mapped['Store'] = relationship('Store', back_populates='purchase')
    delivery: Mapped[list['Delivery']] = relationship('Delivery', back_populates='purchase')
    purchase_product: Mapped[list['PurchaseProduct']] = relationship('PurchaseProduct', back_populates='purchase')


class Delivery(Base):
    __tablename__ = 'delivery'
    __table_args__ = (
        ForeignKeyConstraint(['purchase_id'], ['purchase.purchase_id'], ondelete='CASCADE', name='delivery_fkpurchase'),
        PrimaryKeyConstraint('delivery_id', name='delivery_pkey')
    )

    delivery_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    purchase_id: Mapped[int] = mapped_column(Integer, nullable=False)
    delivery_date: Mapped[Optional[datetime.date]] = mapped_column(Date)

    purchase: Mapped['Purchase'] = relationship('Purchase', back_populates='delivery')


class HistoryPrice(Base):
    __tablename__ = 'history_price'
    __table_args__ = (
        CheckConstraint('new_price >= 0::numeric', name='history_price_new_price_check'),
        ForeignKeyConstraint(['product_id'], ['product.product_id'], ondelete='CASCADE', name='fk_history_product'),
        ForeignKeyConstraint(['store_id'], ['store.store_id'], ondelete='CASCADE', name='fk_history_store'),
        PrimaryKeyConstraint('hp_id', name='history_price_pkey')
    )

    hp_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date_price_change: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    new_price: Mapped[decimal.Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    product_id: Mapped[int] = mapped_column(Integer, nullable=False)
    store_id: Mapped[int] = mapped_column(Integer, nullable=False)

    product: Mapped['Product'] = relationship('Product', back_populates='history_price')
    store: Mapped['Store'] = relationship('Store', back_populates='history_price')


class ProductStore(Base):
    __tablename__ = 'product_store'
    __table_args__ = (
        CheckConstraint('current_price >= 0::numeric', name='product_store_current_price_check'),
        CheckConstraint('product_count >= 0', name='product_store_product_count_check'),
        ForeignKeyConstraint(['product_id'], ['product.product_id'], ondelete='CASCADE', name='fk_ps_product'),
        ForeignKeyConstraint(['store_id'], ['store.store_id'], ondelete='CASCADE', name='fk_ps_store'),
        PrimaryKeyConstraint('product_id', 'store_id', name='product_store_pkey')
    )

    product_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    store_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    current_price: Mapped[decimal.Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    product_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))

    product: Mapped['Product'] = relationship('Product', back_populates='product_store')
    store: Mapped['Store'] = relationship('Store', back_populates='product_store')


class PurchaseProduct(Base):
    __tablename__ = 'purchase_product'
    __table_args__ = (
        CheckConstraint('product_count > 0', name='purchase_product_product_count_check'),
        ForeignKeyConstraint(['product_id'], ['product.product_id'], ondelete='RESTRICT', name='fk_items_product'),
        ForeignKeyConstraint(['purchase_id'], ['purchase.purchase_id'], ondelete='CASCADE', name='fk_items_purchase'),
        PrimaryKeyConstraint('purchase_id', 'product_id', name='purchase_product_pkey')
    )

    purchase_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_count: Mapped[int] = mapped_column(Integer, nullable=False)
    final_price: Mapped[decimal.Decimal] = mapped_column(Numeric(15, 2))

    product: Mapped['Product'] = relationship('Product', back_populates='purchase_product')
    purchase: Mapped['Purchase'] = relationship('Purchase', back_populates='purchase_product')

"""Run `python app.py` to launch the Arewa Restaurant desktop application."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from decimal import Decimal, InvalidOperation
from restaurant_core import Restaurant, money


class ArewaStudio:
    def __init__(self, root):
        self.root = root
        root.title('Arewa Restaurant Management Studio')
        root.geometry('1040x680')
        self.restaurant = Restaurant()
        self.cart = {}
        header = tk.Frame(root, bg='#172b42', padx=22, pady=20)
        header.pack(fill='x')
        tk.Label(header, text='AREWA RESTAURANT', font=('Segoe UI', 23, 'bold'), bg='#172b42', fg='white').pack(anchor='w')
        tk.Label(header, text='Menu • Orders • Inventory • Sales insights', bg='#172b42', fg='#c8d7e5').pack(anchor='w')
        self.summary = ttk.Label(root, font=('Segoe UI', 12, 'bold'), padding=15)
        self.summary.pack(fill='x')
        tabs = ttk.Notebook(root)
        tabs.pack(fill='both', expand=True, padx=15, pady=12)
        menu = ttk.Frame(tabs, padding=15)
        ordering = ttk.Frame(tabs, padding=15)
        sales = ttk.Frame(tabs, padding=15)
        tabs.add(menu, text='Menu & stock')
        tabs.add(ordering, text='New order')
        tabs.add(sales, text='Sales & insights')
        actions = ttk.Frame(menu)
        actions.pack(fill='x')
        self.button(actions, 'Register meal', self.add_meal)
        self.button(actions, 'Update selected price', self.update_price)
        self.button(actions, 'Restock selected', self.restock)
        self.menu_table = self.table(menu, ('ID', 'Meal', 'Category', 'Price', 'Stock'))
        top = ttk.Frame(ordering)
        top.pack(fill='x')
        ttk.Label(top, text='Customer').pack(side='left')
        self.customer = ttk.Entry(top, width=25)
        self.customer.pack(side='left', padx=8)
        self.kind = ttk.Combobox(top, values=('Walk-in', 'Takeaway'), state='readonly', width=15)
        self.kind.set('Walk-in')
        self.kind.pack(side='left')
        selector = ttk.Frame(ordering)
        selector.pack(fill='x', pady=12)
        self.meal_picker = ttk.Combobox(selector, state='readonly', width=42)
        self.meal_picker.pack(side='left', padx=(0, 8))
        self.qty = ttk.Spinbox(selector, from_=1, to=10000, width=8)
        self.qty.set('1')
        self.qty.pack(side='left', padx=(0, 8))
        self.button(selector, 'Add to basket', self.add_to_cart)
        self.cart_table = self.table(ordering, ('Meal', 'Quantity', 'Unit price', 'Subtotal'))
        checkout = ttk.Frame(ordering)
        checkout.pack(fill='x')
        self.cart_total = ttk.Label(checkout, font=('Segoe UI', 14, 'bold'))
        self.cart_total.pack(side='left', padx=(0, 16))
        self.button(checkout, 'Remove selected', self.remove_from_cart)
        self.button(checkout, 'Complete order', self.checkout)
        self.sales_table = self.table(sales, ('Order #', 'Customer', 'Type', 'Date', 'Total'))
        self.insights = tk.Text(sales, height=6, bg='#e9f5ee', fg='#173b2b', wrap='word', font=('Segoe UI', 10), padx=12, pady=10)
        self.insights.pack(fill='x')
        self.refresh()

    def button(self, parent, label, callback):
        ttk.Button(parent, text=label, command=callback).pack(side='left', padx=(0, 8), pady=5)

    def table(self, parent, columns):
        holder = ttk.Frame(parent)
        holder.pack(fill='both', expand=True, pady=10)
        tree = ttk.Treeview(holder, columns=columns, show='headings')
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=150, minwidth=85)
        tree.pack(side='left', fill='both', expand=True)
        scrollbar = ttk.Scrollbar(holder, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        return tree

    def ask(self, title, label):
        return simpledialog.askstring(title, label, parent=self.root)

    def selected_meal(self):
        selected = self.menu_table.selection()
        if not selected:
            messagebox.showinfo('Select meal', 'Select a meal in the menu table.')
            return None
        return self.restaurant.find_meal(int(self.menu_table.item(selected[0], 'values')[0]))

    def add_meal(self):
        values = []
        for label in ('Meal name', 'Category', 'Price in NGN', 'Available quantity'):
            answer = self.ask('Register meal', label)
            if answer is None:
                return
            values.append(answer)
        try:
            if not values[3].isdecimal():
                raise ValueError('Quantity must be a whole number.')
            self.restaurant.add_meal(values[0], values[1], Decimal(values[2]), int(values[3]))
            self.refresh()
        except (ValueError, InvalidOperation) as exc:
            messagebox.showerror('Invalid meal', str(exc))

    def update_price(self):
        meal = self.selected_meal()
        if meal is None:
            return
        value = self.ask('Update price', f'New price for {meal.name}')
        if value is None:
            return
        try:
            self.restaurant.update_price(meal.id, Decimal(value))
            self.refresh()
        except (ValueError, InvalidOperation) as exc:
            messagebox.showerror('Invalid price', str(exc))

    def restock(self):
        meal = self.selected_meal()
        if meal is None:
            return
        value = self.ask('Restock', f'Additional portions of {meal.name}')
        if value is None:
            return
        try:
            if not value.isdecimal():
                raise ValueError('Enter a positive whole number.')
            self.restaurant.restock(meal.id, int(value))
            self.refresh()
        except ValueError as exc:
            messagebox.showerror('Invalid quantity', str(exc))

    def add_to_cart(self):
        index = self.meal_picker.current()
        if index < 0:
            messagebox.showwarning('Choose meal', 'Select a meal first.')
            return
        meal = self.restaurant.meals[index]
        try:
            quantity = int(self.qty.get())
            if quantity < 1 or quantity + self.cart.get(meal.id, 0) > meal.quantity:
                raise ValueError(f'Only {meal.quantity} portions available.')
            self.cart[meal.id] = self.cart.get(meal.id, 0) + quantity
            self.refresh_cart()
        except ValueError as exc:
            messagebox.showerror('Invalid quantity', str(exc))

    def remove_from_cart(self):
        for selected in self.cart_table.selection():
            self.cart.pop(int(selected), None)
        self.refresh_cart()

    def refresh_cart(self):
        self.cart_table.delete(*self.cart_table.get_children())
        total = Decimal('0')
        for meal_id, quantity in self.cart.items():
            meal = self.restaurant.find_meal(meal_id)
            if meal:
                subtotal = meal.price * quantity
                total += subtotal
                self.cart_table.insert('', 'end', iid=str(meal_id), values=(meal.name, quantity, money(meal.price), money(subtotal)))
        self.cart_total.configure(text=f'Total: {money(total)}')

    def checkout(self):
        try:
            order = self.restaurant.create_order(self.customer.get(), self.kind.get(), list(self.cart.items()))
            receipt = [f'AREWA RESTAURANT - RECEIPT #{order.id}', f'Customer: {order.customer}', f'Type: {order.order_type}', '']
            receipt += [f'{item.name} x{item.quantity}: {money(item.subtotal())}' for item in order.items]
            receipt += ['', f'TOTAL: {money(order.total())}']
            self.cart.clear()
            self.customer.delete(0, 'end')
            self.refresh()
            messagebox.showinfo('Order receipt', '\n'.join(receipt))
        except ValueError as exc:
            messagebox.showerror('Order rejected', str(exc))

    def refresh(self):
        r = self.restaurant
        self.summary.configure(text=f'{len(r.meals)} meals    •    Stock: {money(r.stock_value())}    •    {len(r.orders)} orders    •    Sales: {money(r.total_sales())}')
        self.menu_table.delete(*self.menu_table.get_children())
        for meal in r.meals:
            self.menu_table.insert('', 'end', values=(meal.id, meal.name, meal.category, money(meal.price), meal.quantity))
        self.meal_picker['values'] = [f'{meal.name} • {money(meal.price)} • {meal.quantity} left' for meal in r.meals]
        if r.meals:
            self.meal_picker.current(0)
        self.sales_table.delete(*self.sales_table.get_children())
        for order in reversed(r.orders):
            self.sales_table.insert('', 'end', values=(order.id, order.customer, order.order_type, order.timestamp[:16].replace('T', ' '), money(order.total())))
        popular = r.popular_meals()
        low = [meal.name for meal in r.meals if meal.quantity <= 5]
        lines = ['EXPLAINABLE SALES INSIGHTS (rule-based, not AI predictions)', '',
                 f'Top seller: {popular[0][0]} ({popular[0][1]} sold)' if popular else 'No sales yet.',
                 'Low-stock items (5 or fewer): ' + (', '.join(low) if low else 'None'),
                 f'Average order: {money(r.total_sales() / len(r.orders))}' if r.orders else 'Average order: no orders yet']
        self.insights.configure(state='normal')
        self.insights.delete('1.0', 'end')
        self.insights.insert('1.0', '\n'.join(lines))
        self.insights.configure(state='disabled')
        self.refresh_cart()


if __name__ == '__main__':
    window = tk.Tk()
    ArewaStudio(window)
    window.mainloop()

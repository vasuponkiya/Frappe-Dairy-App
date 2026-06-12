import frappe
from frappe.model.document import Document

class MilkCollection(Document):
    
	def autoname(self):
		"""
		Daily reset series: MC-YYYYMMDD-0001
		"""
		date_str = self.collection_date if self.collection_date else nowdate()
		today_str = date_str.replace("-", "")
		prefix = f"MC-{today_str}-"

		# Get last Milk Collection for today
		last = frappe.db.sql(
			"""
			SELECT name FROM `tabMilk Collection`
			WHERE name LIKE %s
			ORDER BY name DESC
			LIMIT 1
			""", prefix + "%", as_dict=1
		)

		if last:
			last_no = int(last[0].name.split("-")[-1])
			next_no = last_no + 1
		else:
			next_no = 1

		self.name = f"{prefix}{str(next_no).zfill(4)}"
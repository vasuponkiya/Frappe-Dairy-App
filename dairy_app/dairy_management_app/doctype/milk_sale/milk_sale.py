# Copyright (c) 2026, vasu and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MilkSale(Document):

	def autoname(self):
		"""
		Daily reset series: MS-YYYYMMDD-0001
		"""
		date_str = self.date if self.date else nowdate()
		today_str = date_str.replace("-", "")
		prefix = f"MS-{today_str}-"

		# Get last Milk Sale for today
		last = frappe.db.sql(
			"""
			SELECT name FROM `tabMilk Sale`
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
	

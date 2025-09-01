import json
import os
import time
from datetime import datetime

class MockBlockchainManager:
    """Mock blockchain manager for prototype demonstration"""
    
    def __init__(self):
        self.data_file = 'blockchain/mock_data.json'
        self.assets = {}
        self.departments = {}
        self.maintenance_logs = {}
        self.audit_logs = {}
        self.asset_ids = []
        self.department_names = []
        
        # Load existing data if available
        self._load_data()
    
    def _load_data(self):
        """Load data from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.assets = data.get('assets', {})
                    self.departments = data.get('departments', {})
                    self.maintenance_logs = data.get('maintenance_logs', {})
                    self.audit_logs = data.get('audit_logs', {})
                    self.asset_ids = data.get('asset_ids', [])
                    self.department_names = data.get('department_names', [])
            except Exception as e:
                print(f"Warning: Could not load existing data: {e}")
    
    def _save_data(self):
        """Save data to file"""
        os.makedirs('blockchain', exist_ok=True)
        data = {
            'assets': self.assets,
            'departments': self.departments,
            'maintenance_logs': self.maintenance_logs,
            'audit_logs': self.audit_logs,
            'asset_ids': self.asset_ids,
            'department_names': self.department_names
        }
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def add_department(self, name, manager, contact_info):
        """Add a new department"""
        try:
            if name in self.departments:
                return False, "Department already exists"
            
            current_time = int(time.time())
            
            self.departments[name] = {
                'name': name,
                'manager': manager,
                'contactInfo': contact_info,
                'isActive': True,
                'createdAt': current_time
            }
            
            self.department_names.append(name)
            
            self._save_data()
            return True, "Department added successfully"
        except Exception as e:
            return False, str(e)
    
    def get_all_departments(self):
        """Get all departments"""
        try:
            return True, self.department_names
        except Exception as e:
            return False, str(e)
    
    def get_department_count(self):
        """Get total number of departments"""
        try:
            return True, len(self.department_names)
        except Exception as e:
            return False, str(e)
    
    def add_asset(self, asset_id, name, description, location, department, asset_type, 
                  purchase_date, audit_periodicity, unit_cost_rupees, supplier, warranty_expiry):
        """Add a new asset"""
        try:
            if asset_id in self.assets:
                return False, "Asset already exists"
            
            if department not in self.departments:
                return False, "Department does not exist"
            
            current_time = int(time.time())
            next_audit_due = current_time + (audit_periodicity * 24 * 60 * 60)  # Convert days to seconds
            
            self.assets[asset_id] = {
                'assetId': asset_id,
                'name': name,
                'description': description,
                'location': location,
                'department': department,
                'assetType': asset_type,
                'purchaseDate': purchase_date,
                'lastMaintenance': 0,
                'lastAudit': 0,
                'nextAuditDue': next_audit_due,
                'auditPeriodicity': audit_periodicity,
                'isActive': True,
                'createdAt': current_time,
                'unitCostInRupees': unit_cost_rupees,
                'supplier': supplier,
                'warrantyExpiry': warranty_expiry
            }
            
            self.asset_ids.append(asset_id)
            
            # Add initial audit log
            if asset_id not in self.audit_logs:
                self.audit_logs[asset_id] = []
            
            self.audit_logs[asset_id].append({
                'timestamp': current_time,
                'action': 'Asset Created',
                'performedBy': 'Admin',
                'details': 'Asset registered in the system',
                'status': 0,  # PENDING
                'locationVerified': location,
                'itemPresent': True,
                'remarks': 'Initial registration'
            })
            
            self._save_data()
            return True, "Asset added successfully"
        except Exception as e:
            return False, str(e)
    
    def get_asset(self, asset_id):
        """Get asset details"""
        try:
            if asset_id not in self.assets:
                return False, "Asset not found"
            
            asset = self.assets[asset_id]
            # Return in the same format as the real blockchain
            return True, (
                asset['assetId'],
                asset['name'],
                asset['description'],
                asset['location'],
                asset['department'],
                asset['assetType'],
                asset['purchaseDate'],
                asset['lastMaintenance'],
                asset['lastAudit'],
                asset['nextAuditDue'],
                asset['auditPeriodicity'],
                asset['isActive'],
                asset['createdAt'],
                asset['unitCostInRupees'],
                asset['supplier'],
                asset['warrantyExpiry']
            )
        except Exception as e:
            return False, str(e)
    
    def get_all_assets(self):
        """Get all assets"""
        try:
            assets = []
            for asset_id in self.asset_ids:
                success, asset = self.get_asset(asset_id)
                if success:
                    assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def get_assets_by_department(self, department):
        """Get assets by department"""
        try:
            assets = []
            for asset_id in self.asset_ids:
                if self.assets[asset_id]['department'] == department:
                    success, asset = self.get_asset(asset_id)
                    if success:
                        assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def get_assets_by_type(self, asset_type):
        """Get assets by type"""
        try:
            assets = []
            for asset_id in self.asset_ids:
                if self.assets[asset_id]['assetType'] == asset_type and self.assets[asset_id]['isActive']:
                    success, asset = self.get_asset(asset_id)
                    if success:
                        assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def get_assets_due_for_audit(self):
        """Get assets due for audit"""
        try:
            current_time = int(time.time())
            assets = []
            for asset_id in self.asset_ids:
                if (self.assets[asset_id]['nextAuditDue'] <= current_time and 
                    self.assets[asset_id]['isActive']):
                    success, asset = self.get_asset(asset_id)
                    if success:
                        assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def log_maintenance(self, asset_id, description, performed_by, cost, 
                       parts_replaced, next_maintenance_due):
        """Log maintenance for an asset"""
        try:
            if asset_id not in self.assets:
                return False, "Asset not found"
            
            current_time = int(time.time())
            
            if asset_id not in self.maintenance_logs:
                self.maintenance_logs[asset_id] = []
            
            self.maintenance_logs[asset_id].append({
                'timestamp': current_time,
                'description': description,
                'performedBy': performed_by,
                'cost': cost,
                'partsReplaced': parts_replaced,
                'nextMaintenanceDue': next_maintenance_due
            })
            
            # Update last maintenance date
            self.assets[asset_id]['lastMaintenance'] = current_time
            
            # Add audit log
            if asset_id not in self.audit_logs:
                self.audit_logs[asset_id] = []
            
            self.audit_logs[asset_id].append({
                'timestamp': current_time,
                'action': 'Maintenance Logged',
                'performedBy': performed_by,
                'details': description,
                'status': 1,  # VERIFIED
                'locationVerified': self.assets[asset_id]['location'],
                'itemPresent': True,
                'remarks': 'Maintenance completed'
            })
            
            self._save_data()
            return True, "Maintenance logged successfully"
        except Exception as e:
            return False, str(e)
    
    def perform_audit(self, asset_id, performed_by, item_present, location_verified, remarks):
        """Perform asset audit"""
        try:
            if asset_id not in self.assets:
                return False, "Asset not found"
            
            current_time = int(time.time())
            
            if asset_id not in self.audit_logs:
                self.audit_logs[asset_id] = []
            
            # Determine audit status based on item presence and condition
            if not item_present:
                status = 3  # LOST
                audit_details = 'Asset not found during audit'
            else:
                status = 1  # VERIFIED
                audit_details = 'Asset verified and present'
            
            self.audit_logs[asset_id].append({
                'timestamp': current_time,
                'action': 'Asset Audit',
                'performedBy': performed_by,
                'details': audit_details,
                'status': status,
                'locationVerified': location_verified,
                'itemPresent': item_present,
                'remarks': remarks
            })
            
            # Update last audit and next audit due
            self.assets[asset_id]['lastAudit'] = current_time
            self.assets[asset_id]['nextAuditDue'] = current_time + (self.assets[asset_id]['auditPeriodicity'] * 24 * 60 * 60)
            
            # Update location if changed
            if location_verified != self.assets[asset_id]['location']:
                self.assets[asset_id]['location'] = location_verified
            
            # Mark asset as inactive if not found
            if not item_present:
                self.assets[asset_id]['isActive'] = False
            
            self._save_data()
            return True, "Audit performed successfully"
        except Exception as e:
            return False, str(e)
    
    def update_audit_periodicity(self, asset_id, new_periodicity):
        """Update audit periodicity for an asset"""
        try:
            if asset_id not in self.assets:
                return False, "Asset not found"
            
            current_time = int(time.time())
            
            self.assets[asset_id]['auditPeriodicity'] = new_periodicity
            self.assets[asset_id]['nextAuditDue'] = current_time + (new_periodicity * 24 * 60 * 60)
            
            # Add audit log
            if asset_id not in self.audit_logs:
                self.audit_logs[asset_id] = []
            
            self.audit_logs[asset_id].append({
                'timestamp': current_time,
                'action': 'Audit Periodicity Updated',
                'performedBy': 'Admin',
                'details': 'Audit frequency changed',
                'status': 1,  # VERIFIED
                'locationVerified': self.assets[asset_id]['location'],
                'itemPresent': True,
                'remarks': 'Periodicity updated'
            })
            
            self._save_data()
            return True, "Audit periodicity updated successfully"
        except Exception as e:
            return False, str(e)
    
    def get_maintenance_logs(self, asset_id):
        """Get maintenance logs for an asset"""
        try:
            if asset_id not in self.maintenance_logs:
                return True, []
            
            logs = self.maintenance_logs[asset_id]
            # Return in the same format as the real blockchain
            formatted_logs = []
            for log in logs:
                formatted_logs.append((
                    log['timestamp'],
                    log['description'],
                    log['performedBy'],
                    log['cost'],
                    log['partsReplaced'],
                    log['nextMaintenanceDue']
                ))
            return True, formatted_logs
        except Exception as e:
            return False, str(e)
    
    def get_audit_logs(self, asset_id):
        """Get audit logs for an asset"""
        try:
            if asset_id not in self.audit_logs:
                return True, []
            
            logs = self.audit_logs[asset_id]
            # Return in the same format as the real blockchain
            formatted_logs = []
            for log in logs:
                formatted_logs.append((
                    log['timestamp'],
                    log['action'],
                    log['performedBy'],
                    log['details'],
                    log['status'],
                    log['locationVerified'],
                    log['itemPresent'],
                    log['remarks']
                ))
            return True, formatted_logs
        except Exception as e:
            return False, str(e)
    
    def get_asset_count(self):
        """Get total number of assets"""
        try:
            return True, len(self.asset_ids)
        except Exception as e:
            return False, str(e)
    
    def format_timestamp(self, timestamp):
        """Convert timestamp to readable format"""
        return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp))
    
    def get_asset_type_name(self, asset_type):
        """Convert asset type enum to readable name"""
        asset_types = {
            0: "PERMANENT",
            1: "CONSUMABLE", 
            2: "EQUIPMENT",
            3: "SOFTWARE",
            4: "FURNITURE"
        }
        return asset_types.get(asset_type, "UNKNOWN")
    
    def get_audit_status_name(self, status):
        """Convert audit status enum to readable name"""
        audit_statuses = {
            0: "PENDING",
            1: "VERIFIED",
            2: "DISCREPANCY",
            3: "LOST"
        }
        return audit_statuses.get(status, "UNKNOWN")

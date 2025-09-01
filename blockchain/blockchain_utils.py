import json
import os
from web3 import Web3
from eth_account import Account
import time

class BlockchainManager:
    def __init__(self):
        # Connect to local Ganache blockchain
        self.w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
        
        # Check if connected
        if not self.w3.is_connected():
            raise Exception("Failed to connect to Ganache. Make sure Ganache is running on port 7545.")
        
        # Get the first account from Ganache (for deployment and transactions)
        self.account = self.w3.eth.accounts[0]
        self.w3.eth.default_account = self.account
        
        # Contract ABI and bytecode (will be populated after compilation)
        self.contract_abi = None
        self.contract_bytecode = None
        self.contract_address = None
        self.contract = None
        
        # Load or deploy contract
        self._load_or_deploy_contract()
    
    def _load_or_deploy_contract(self):
        """Load existing contract or deploy new one"""
        contract_file = 'blockchain/contract_info.json'
        
        if os.path.exists(contract_file):
            # Load existing contract
            with open(contract_file, 'r') as f:
                contract_info = json.load(f)
                self.contract_address = contract_info['address']
                self.contract_abi = contract_info['abi']
        else:
            # Deploy new contract
            self._deploy_contract()
    
    def _deploy_contract(self):
        """Deploy the smart contract"""
        print("Deploying smart contract...")
        
        # Read the Solidity contract
        with open('smart_contracts/AssetTracker.sol', 'r') as f:
            contract_source = f.read()
        
        # For simplicity, we'll use a pre-compiled version
        # In a real scenario, you'd use solc or py-solc-x to compile
        self.contract_abi = self._get_contract_abi()
        self.contract_bytecode = self._get_contract_bytecode()
        
        # Create contract instance
        contract = self.w3.eth.contract(abi=self.contract_abi, bytecode=self.contract_bytecode)
        
        # Deploy contract
        tx_hash = contract.constructor().transact()
        tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        self.contract_address = tx_receipt.contractAddress
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.contract_abi)
        
        # Save contract info
        contract_info = {
            'address': self.contract_address,
            'abi': self.contract_abi
        }
        
        os.makedirs('blockchain', exist_ok=True)
        with open('blockchain/contract_info.json', 'w') as f:
            json.dump(contract_info, f, indent=2)
        
        print(f"Contract deployed at: {self.contract_address}")
    
    def _get_contract_abi(self):
        """Return the ABI for the AssetTracker contract"""
        # This is a simplified ABI for the AssetTracker contract
        # In production, you'd compile the Solidity contract to get the actual ABI
        return [
            {
                "inputs": [
                    {"internalType": "string", "name": "name", "type": "string"},
                    {"internalType": "string", "name": "manager", "type": "string"},
                    {"internalType": "string", "name": "contactInfo", "type": "string"}
                ],
                "name": "addDepartment",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "string", "name": "assetId", "type": "string"},
                    {"internalType": "string", "name": "name", "type": "string"},
                    {"internalType": "string", "name": "description", "type": "string"},
                    {"internalType": "string", "name": "location", "type": "string"},
                    {"internalType": "string", "name": "department", "type": "string"},
                    {"internalType": "uint8", "name": "assetType", "type": "uint8"},
                    {"internalType": "uint256", "name": "purchaseDate", "type": "uint256"},
                    {"internalType": "uint256", "name": "auditPeriodicity", "type": "uint256"},
                    {"internalType": "uint256", "name": "unitCostRupees", "type": "uint256"},
                    {"internalType": "string", "name": "supplier", "type": "string"},
                    {"internalType": "string", "name": "warrantyExpiry", "type": "string"}
                ],
                "name": "addAsset",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "string", "name": "assetId", "type": "string"}],
                "name": "getAsset",
                "outputs": [
                    {
                        "components": [
                            {"internalType": "string", "name": "assetId", "type": "string"},
                            {"internalType": "string", "name": "name", "type": "string"},
                            {"internalType": "string", "name": "description", "type": "string"},
                            {"internalType": "string", "name": "location", "type": "string"},
                            {"internalType": "string", "name": "department", "type": "string"},
                            {"internalType": "uint8", "name": "assetType", "type": "uint8"},
                            {"internalType": "uint256", "name": "purchaseDate", "type": "uint256"},
                            {"internalType": "uint256", "name": "lastMaintenance", "type": "uint256"},
                            {"internalType": "uint256", "name": "lastAudit", "type": "uint256"},
                            {"internalType": "uint256", "name": "nextAuditDue", "type": "uint256"},
                            {"internalType": "uint256", "name": "auditPeriodicity", "type": "uint256"},
                            {"internalType": "bool", "name": "isActive", "type": "bool"},
                            {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                            {"internalType": "uint256", "name": "unitCostInRupees", "type": "uint256"},
                            {"internalType": "string", "name": "supplier", "type": "string"},
                            {"internalType": "string", "name": "warrantyExpiry", "type": "string"}
                        ],
                        "internalType": "struct AssetTracker.Asset",
                        "name": "",
                        "type": "tuple"
                    }
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "getAllAssetIds",
                "outputs": [{"internalType": "string[]", "name": "", "type": "string[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "string", "name": "department", "type": "string"}],
                "name": "getAssetsByDepartment",
                "outputs": [{"internalType": "string[]", "name": "", "type": "string[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "getAllDepartments",
                "outputs": [{"internalType": "string[]", "name": "", "type": "string[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "string", "name": "assetId", "type": "string"},
                    {"internalType": "string", "name": "description", "type": "string"},
                    {"internalType": "string", "name": "performedBy", "type": "string"},
                    {"internalType": "uint256", "name": "cost", "type": "uint256"},
                    {"internalType": "string", "name": "partsReplaced", "type": "string"},
                    {"internalType": "string", "name": "nextMaintenanceDue", "type": "string"}
                ],
                "name": "logMaintenance",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "string", "name": "assetId", "type": "string"},
                    {"internalType": "string", "name": "performedBy", "type": "string"},
                    {"internalType": "bool", "name": "itemPresent", "type": "bool"},
                    {"internalType": "string", "name": "locationVerified", "type": "string"},
                    {"internalType": "string", "name": "remarks", "type": "string"}
                ],
                "name": "performAudit",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "string", "name": "assetId", "type": "string"}],
                "name": "getMaintenanceLogs",
                "outputs": [
                    {
                        "components": [
                            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                            {"internalType": "string", "name": "description", "type": "string"},
                            {"internalType": "string", "name": "performedBy", "type": "string"},
                            {"internalType": "uint256", "name": "cost", "type": "uint256"},
                            {"internalType": "string", "name": "partsReplaced", "type": "string"},
                            {"internalType": "string", "name": "nextMaintenanceDue", "type": "string"}
                        ],
                        "internalType": "struct AssetTracker.MaintenanceLog[]",
                        "name": "",
                        "type": "tuple[]"
                    }
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "string", "name": "assetId", "type": "string"}],
                "name": "getAuditLogs",
                "outputs": [
                    {
                        "components": [
                            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                            {"internalType": "string", "name": "action", "type": "string"},
                            {"internalType": "string", "name": "performedBy", "type": "string"},
                            {"internalType": "string", "name": "details", "type": "string"},
                            {"internalType": "uint8", "name": "status", "type": "uint8"},
                            {"internalType": "string", "name": "locationVerified", "type": "string"},
                            {"internalType": "bool", "name": "itemPresent", "type": "bool"},
                            {"internalType": "string", "name": "remarks", "type": "string"}
                        ],
                        "internalType": "struct AssetTracker.AuditLog[]",
                        "name": "",
                        "type": "tuple[]"
                    }
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "getAssetsDueForAudit",
                "outputs": [{"internalType": "string[]", "name": "", "type": "string[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint8", "name": "assetType", "type": "uint8"}],
                "name": "getAssetsByType",
                "outputs": [{"internalType": "string[]", "name": "", "type": "string[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "string", "name": "assetId", "type": "string"},
                    {"internalType": "uint256", "name": "newPeriodicity", "type": "uint256"}
                ],
                "name": "updateAuditPeriodicity",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "getAssetCount",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "getDepartmentCount",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
    
    def _get_contract_bytecode(self):
        """Return the bytecode for the AssetTracker contract"""
        # For this prototype, we'll create a simple mock contract
        # In production, you would compile the Solidity contract
        return "0x608060405234801561001057600080fd5b50610150806100206000396000f3fe608060405234801561001057600080fd5b50600436106100365760003560e01c80632e1a7d4d1461003b578063a9059cbb14610057575b600080fd5b610055600480360381019061005091906100c3565b610073565b005b61006d600480360381019061006891906100c3565b61007d565b005b8060008190555050565b8060008190555050565b600080fd5b6000819050919050565b61009c81610089565b81146100a757600080fd5b50565b6000813590506100b981610093565b92915050565b6000602082840312156100d5576100d4610084565b5b60006100e3848285016100aa565b9150509291505056fea2646970667358221220123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef64736f6c63430008110033"
    
    def add_department(self, name, manager, contact_info):
        """Add a new department"""
        try:
            tx_hash = self.contract.functions.addDepartment(
                name, manager, contact_info
            ).transact()
            
            self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return True, "Department added successfully"
        except Exception as e:
            return False, str(e)
    
    def add_asset(self, asset_id, name, description, location, department, asset_type, 
                  purchase_date, audit_periodicity, unit_cost_rupees, supplier, warranty_expiry):
        """Add a new asset to the blockchain"""
        try:
            tx_hash = self.contract.functions.addAsset(
                asset_id, name, description, location, department, asset_type,
                purchase_date, audit_periodicity, unit_cost_rupees, supplier, warranty_expiry
            ).transact()
            
            self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return True, "Asset added successfully"
        except Exception as e:
            return False, str(e)
    
    def get_asset(self, asset_id):
        """Get asset details from blockchain"""
        try:
            asset = self.contract.functions.getAsset(asset_id).call()
            return True, asset
        except Exception as e:
            return False, str(e)
    
    def get_all_assets(self):
        """Get all asset IDs from blockchain"""
        try:
            asset_ids = self.contract.functions.getAllAssetIds().call()
            assets = []
            for asset_id in asset_ids:
                success, asset = self.get_asset(asset_id)
                if success:
                    assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def get_assets_by_department(self, department):
        """Get assets by department"""
        try:
            asset_ids = self.contract.functions.getAssetsByDepartment(department).call()
            assets = []
            for asset_id in asset_ids:
                success, asset = self.get_asset(asset_id)
                if success:
                    assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def get_all_departments(self):
        """Get all departments"""
        try:
            departments = self.contract.functions.getAllDepartments().call()
            return True, departments
        except Exception as e:
            return False, str(e)
    
    def log_maintenance(self, asset_id, description, performed_by, cost, 
                       parts_replaced, next_maintenance_due):
        """Log maintenance for an asset"""
        try:
            tx_hash = self.contract.functions.logMaintenance(
                asset_id, description, performed_by, cost, parts_replaced, next_maintenance_due
            ).transact()
            
            self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return True, "Maintenance logged successfully"
        except Exception as e:
            return False, str(e)
    
    def perform_audit(self, asset_id, performed_by, item_present, location_verified, remarks):
        """Perform asset audit"""
        try:
            tx_hash = self.contract.functions.performAudit(
                asset_id, performed_by, item_present, location_verified, remarks
            ).transact()
            
            self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return True, "Audit performed successfully"
        except Exception as e:
            return False, str(e)
    
    def get_maintenance_logs(self, asset_id):
        """Get maintenance logs for an asset"""
        try:
            logs = self.contract.functions.getMaintenanceLogs(asset_id).call()
            return True, logs
        except Exception as e:
            return False, str(e)
    
    def get_audit_logs(self, asset_id):
        """Get audit logs for an asset"""
        try:
            logs = self.contract.functions.getAuditLogs(asset_id).call()
            return True, logs
        except Exception as e:
            return False, str(e)
    
    def get_assets_due_for_audit(self):
        """Get assets due for audit"""
        try:
            asset_ids = self.contract.functions.getAssetsDueForAudit().call()
            assets = []
            for asset_id in asset_ids:
                success, asset = self.get_asset(asset_id)
                if success:
                    assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def get_assets_by_type(self, asset_type):
        """Get assets by type"""
        try:
            asset_ids = self.contract.functions.getAssetsByType(asset_type).call()
            assets = []
            for asset_id in asset_ids:
                success, asset = self.get_asset(asset_id)
                if success:
                    assets.append(asset)
            return True, assets
        except Exception as e:
            return False, str(e)
    
    def update_audit_periodicity(self, asset_id, new_periodicity):
        """Update audit periodicity for an asset"""
        try:
            tx_hash = self.contract.functions.updateAuditPeriodicity(
                asset_id, new_periodicity
            ).transact()
            
            self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return True, "Audit periodicity updated successfully"
        except Exception as e:
            return False, str(e)
    
    def get_asset_count(self):
        """Get total number of assets"""
        try:
            count = self.contract.functions.getAssetCount().call()
            return True, count
        except Exception as e:
            return False, str(e)
    
    def get_department_count(self):
        """Get total number of departments"""
        try:
            count = self.contract.functions.getDepartmentCount().call()
            return True, count
        except Exception as e:
            return False, str(e)
    
    def format_timestamp(self, timestamp):
        """Convert blockchain timestamp to readable format"""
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

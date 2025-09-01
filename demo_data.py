#!/usr/bin/env python3
"""
Demo script to add sample assets to the blockchain
Run this after starting the application to populate with test data
"""

import time
from blockchain.blockchain_utils import BlockchainManager
from blockchain.mock_blockchain import MockBlockchainManager
from blockchain.qr_utils import QRCodeGenerator

def add_demo_assets():
    """Add sample assets to the blockchain"""
    
    # Initialize blockchain manager
    try:
        blockchain_manager = BlockchainManager()
        print("✅ Connected to real blockchain")
    except Exception as e:
        print(f"⚠️  Real blockchain connection failed: {e}")
        print("🔄 Using mock blockchain for demo")
        try:
            blockchain_manager = MockBlockchainManager()
            print("✅ Mock blockchain initialized")
        except Exception as mock_e:
            print(f"❌ Mock blockchain failed: {mock_e}")
            return
    
    try:
        qr_generator = QRCodeGenerator()
        print("✅ QR code generator initialized")
    except Exception as e:
        print(f"❌ QR code generator failed: {e}")
        qr_generator = None
    
    # Sample assets data
    demo_assets = [
        {
            'asset_id': 'PC-001',
            'name': 'Dell OptiPlex 7090',
            'description': 'Desktop computer with Intel i7 processor, 16GB RAM, 512GB SSD',
            'location': 'IT Office - Building A, Floor 2',
            'assigned_to': 'IT Department',
            'purchase_date': int(time.time()) - 86400 * 30  # 30 days ago
        },
        {
            'asset_id': 'LAPTOP-001',
            'name': 'HP EliteBook 840 G8',
            'description': 'Business laptop with Intel i5 processor, 8GB RAM, 256GB SSD',
            'location': 'Conference Room A',
            'assigned_to': 'Sales Team',
            'purchase_date': int(time.time()) - 86400 * 15  # 15 days ago
        },
        {
            'asset_id': 'PRINTER-001',
            'name': 'HP LaserJet Pro M404n',
            'description': 'Network laser printer, black and white, 40 ppm',
            'location': 'Print Room - Building A, Floor 1',
            'assigned_to': 'Admin Office',
            'purchase_date': int(time.time()) - 86400 * 60  # 60 days ago
        },
        {
            'asset_id': 'MONITOR-001',
            'name': 'Dell UltraSharp 27" 4K',
            'description': '27-inch 4K monitor with USB-C connectivity',
            'location': 'Design Studio - Building B, Floor 3',
            'assigned_to': 'Design Team',
            'purchase_date': int(time.time()) - 86400 * 45  # 45 days ago
        },
        {
            'asset_id': 'SERVER-001',
            'name': 'Dell PowerEdge R740',
            'description': 'Rack server with dual Xeon processors, 64GB RAM, 2TB storage',
            'location': 'Server Room - Building A, Basement',
            'assigned_to': 'IT Infrastructure Team',
            'purchase_date': int(time.time()) - 86400 * 90  # 90 days ago
        }
    ]
    
    print(f"📦 Adding {len(demo_assets)} demo assets...")
    
    for i, asset in enumerate(demo_assets, 1):
        print(f"\n{i}. Adding {asset['name']} ({asset['asset_id']})...")
        
        # Add asset to blockchain (with new parameters)
        success, message = blockchain_manager.add_asset(
            asset['asset_id'],
            asset['name'],
            asset['description'],
            asset['location'],
            asset['assigned_to'],
            2,  # asset_type: EQUIPMENT
            asset['purchase_date'],
            30,  # audit_periodicity: 30 days
            50000,  # unit_cost_rupees: sample cost in rupees
            'Demo Supplier',  # supplier
            '2025-12-31'  # warranty_expiry
        )
        
        if success:
            # Generate QR code
            qr_success, qr_path = qr_generator.generate_qr_code(asset['asset_id'], asset['name'])
            if qr_success:
                print(f"   ✅ Asset added and QR code generated")
            else:
                print(f"   ✅ Asset added but QR code failed: {qr_path}")
        else:
            print(f"   ❌ Failed to add asset: {message}")
    
    # Add some maintenance logs
    print("\n🔧 Adding sample maintenance logs...")
    
    maintenance_logs = [
        {
            'asset_id': 'PC-001',
            'description': 'Software update and system optimization',
            'performed_by': 'IT Technician',
            'cost': 0
        },
        {
            'asset_id': 'LAPTOP-001',
            'description': 'Replaced faulty battery',
            'performed_by': 'Hardware Specialist',
            'cost': 120
        },
        {
            'asset_id': 'PRINTER-001',
            'description': 'Replaced toner cartridge and cleaned print heads',
            'performed_by': 'Maintenance Staff',
            'cost': 45
        },
        {
            'asset_id': 'SERVER-001',
            'description': 'Scheduled maintenance: OS updates and security patches',
            'performed_by': 'System Administrator',
            'cost': 0
        }
    ]
    
    for log in maintenance_logs:
        print(f"   Adding maintenance for {log['asset_id']}...")
        success, message = blockchain_manager.log_maintenance(
            log['asset_id'],
            log['description'],
            log['performed_by'],
            log['cost']
        )
        
        if success:
            print(f"   ✅ Maintenance logged")
        else:
            print(f"   ❌ Failed to log maintenance: {message}")
    
    print("\n🎉 Demo data setup completed!")
    print("\n📋 You can now:")
    print("1. View all assets in the dashboard")
    print("2. Click on any asset to see details")
    print("3. View maintenance history and audit trails")
    print("4. Generate QR codes for each asset")
    print("5. Add more maintenance logs")

if __name__ == "__main__":
    print("🚀 Flask Blockchain Asset Tracker - Demo Data Setup")
    print("=" * 60)
    add_demo_assets()

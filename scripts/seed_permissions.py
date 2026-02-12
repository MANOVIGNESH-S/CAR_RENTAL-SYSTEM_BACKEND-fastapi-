import sys
from pathlib import Path

# Add parent directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Now imports will work
from app.core.database import SessionLocal
from app.models.auth import Permission, Role, RolePermission


def seed_permissions():
    db = SessionLocal()
    
    try:
        # Define all permissions
        permissions_data = [
            # Bookings
            {"name": "bookings:read", "module": "Bookings", "desc": "Read booking information"},
            {"name": "bookings:write", "module": "Bookings", "desc": "Create and update bookings"},
            {"name": "bookings:delete", "module": "Bookings", "desc": "Delete bookings"},
            {"name": "bookings:manage", "module": "Bookings", "desc": "Full booking management"},
            
            # Payments
            {"name": "payments:read", "module": "Payments", "desc": "Read payment information"},
            {"name": "payments:write", "module": "Payments", "desc": "Process payments"},
            {"name": "payments:refund", "module": "Payments", "desc": "Process refunds"},
            
            # Vehicles
            {"name": "vehicles:read", "module": "Vehicles", "desc": "Read vehicle information"},
            {"name": "vehicles:write", "module": "Vehicles", "desc": "Manage vehicles"},
            
            # Users
            {"name": "users:read", "module": "Users", "desc": "Read user information"},
            {"name": "users:write", "module": "Users", "desc": "Manage users"},
        ]
        
        # Create permissions
        permission_map = {}
        for p in permissions_data:
            existing = db.query(Permission).filter(Permission.permissionName == p["name"]).first()
            if not existing:
                perm = Permission(
                    permissionName=p["name"],
                    module=p["module"],
                    description=p["desc"]
                )
                db.add(perm)
                db.flush()
                permission_map[p["name"]] = perm.id
                print(f"✅ Created permission: {p['name']}")
            else:
                permission_map[p["name"]] = existing.id
                print(f"⏭️  Permission exists: {p['name']}")
        
        db.commit()
        
        # Assign permissions to roles
        role_permissions = {
            "superadmin": [  # All permissions
                "bookings:read", "bookings:write", "bookings:delete", "bookings:manage",
                "payments:read", "payments:write", "payments:refund",
                "vehicles:read", "vehicles:write",
                "users:read", "users:write"
            ],
            "admin": [  # Most permissions
                "bookings:read", "bookings:write", "bookings:delete", "bookings:manage",
                "payments:read", "payments:write",
                "vehicles:read", "vehicles:write",
                "users:read"
            ],
            "manager": [  # Booking management only
                "bookings:read", "bookings:write", "bookings:manage",
                "payments:read",
                "vehicles:read",
                "users:read"
            ],
            "user": [  # Basic user permissions
                "bookings:read", "bookings:write",
                "payments:read",
                "vehicles:read"
            ]
        }
        
        for role_name, perms in role_permissions.items():
            role = db.query(Role).filter(Role.roleName == role_name).first()
            if not role:
                print(f"⚠️  Role not found: {role_name}")
                continue
            
            for perm_name in perms:
                perm_id = permission_map.get(perm_name)
                if not perm_id:
                    continue
                
                existing = db.query(RolePermission).filter(
                    RolePermission.roleId == role.id,
                    RolePermission.permissionId == perm_id
                ).first()
                
                if not existing:
                    rp = RolePermission(
                        roleId=role.id,
                        permissionId=perm_id
                    )
                    db.add(rp)
                    print(f"✅ Assigned {perm_name} to {role_name}")
            
            db.commit()
        
        print("\n✅ Permission seeding completed!")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_permissions()
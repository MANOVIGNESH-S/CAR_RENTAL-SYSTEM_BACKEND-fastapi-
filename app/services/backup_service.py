from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.schemas.backup import (
    BackupCreate, BackupResponse, RestoreCreate, RestoreResponse,
    BackupTypeEnum, OperationStatusEnum
)
from app.core.config import settings
from datetime import datetime
from bson import ObjectId
from typing import List, Optional
import subprocess
import os
import requests
import base64
import shutil


MAX_FILE_SIZE = 90 * 1024 * 1024


class BackupService:
    def __init__(self, db: AsyncIOMotorDatabase, postgres_db: Session = None):
        self.backups_collection = db.backups
        self.restores_collection = db.restores
        self.postgres_db = postgres_db
        self.github_token = settings.GITHUB_BACKUP_TOKEN
        self.github_repo = settings.GITHUB_BACKUP_REPO
        self.github_owner = settings.GITHUB_BACKUP_OWNER
    
    def _generate_operation_id(self, op_type: str = "backup") -> str:
        prefix = "BKUP" if op_type == "backup" else "REST"
        return f"{prefix}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    
    async def create_postgres_backup(self, tables: Optional[List[str]] = None) -> tuple:
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"postgres_backup_{timestamp}.sql"
        filepath = f"backups/{filename}"
        
        os.makedirs("backups", exist_ok=True)
        
        db_name = settings.POSTGRES_DB
        db_user = settings.POSTGRES_USER
        db_password = settings.POSTGRES_PASSWORD
        db_host = settings.POSTGRES_HOST
        db_port = settings.POSTGRES_PORT
        
        env = os.environ.copy()
        env['PGPASSWORD'] = db_password
        
        if tables:
            tables_str = " ".join([f"-t {table}" for table in tables])
            cmd = f'pg_dump -h {db_host} -p {db_port} -U {db_user} -d {db_name} --clean --if-exists {tables_str} -f {filepath}'
        else:
            cmd = f'pg_dump -h {db_host} -p {db_port} -U {db_user} -d {db_name} --clean --if-exists -f {filepath}'
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=env)
        
        if result.returncode != 0:
            raise Exception(f"PostgreSQL backup failed: {result.stderr}")
        
        size = os.path.getsize(filepath)
        return filepath, filename, size
    
    async def create_mongodb_backup(self, collections: Optional[List[str]] = None) -> tuple:
        mongo_url = settings.mongo_url
        mongo_db_name = settings.MONGO_DB
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        
        os.makedirs("backups", exist_ok=True)
        
        archive_file = f"backups/mongodb_{timestamp}.archive.gz"
        
        if collections:
            collections_str = " ".join([f"--collection={coll}" for coll in collections])
            cmd = f'mongodump --uri="{mongo_url}" --db={mongo_db_name} {collections_str} --archive={archive_file} --gzip'
        else:
            cmd = f'mongodump --uri="{mongo_url}" --db={mongo_db_name} --archive={archive_file} --gzip'
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"MongoDB backup failed: {result.stderr}")
        
        size = os.path.getsize(archive_file)
        return archive_file, f"mongodb_{timestamp}.archive.gz", size
    
    async def upload_to_github(self, filepath: str, filename: str) -> str:
        file_size = os.path.getsize(filepath)
        
        if file_size > MAX_FILE_SIZE:
            raise Exception(
                f"File too large for GitHub: {file_size / 1024 / 1024:.2f} MB. "
                f"Maximum allowed: {MAX_FILE_SIZE / 1024 / 1024:.0f} MB. "
                f"Consider using AWS S3 or Backblaze B2 for large backups."
            )
        
        with open(filepath, 'rb') as f:
            content = base64.b64encode(f.read()).decode()
        
        url = f"https://api.github.com/repos/{self.github_owner}/{self.github_repo}/contents/{filename}"
        
        headers = {
            "Authorization": f"token {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        data = {
            "message": f"Backup: {filename}",
            "content": content,
            "branch": "main"
        }
        
        response = requests.put(url, headers=headers, json=data)
        
        if response.status_code not in [200, 201]:
            raise Exception(f"GitHub upload failed: {response.json()}")
        
        return response.json()['content']['html_url']
    
    async def download_from_github(self, github_url: str, filename: str) -> str:
        raw_url = github_url.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")
        
        headers = {"Authorization": f"token {self.github_token}"}
        response = requests.get(raw_url, headers=headers)
        
        if response.status_code != 200:
            raise Exception(f"GitHub download failed: {response.status_code}")
        
        os.makedirs("restores", exist_ok=True)
        filepath = f"restores/{filename}"
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        return filepath
    
    async def restore_postgres(self, filepath: str):
        db_name = settings.POSTGRES_DB
        db_user = settings.POSTGRES_USER
        db_password = settings.POSTGRES_PASSWORD
        db_host = settings.POSTGRES_HOST
        db_port = settings.POSTGRES_PORT
        
        env = os.environ.copy()
        env['PGPASSWORD'] = db_password
        
        cmd = f'psql -h {db_host} -p {db_port} -U {db_user} -d {db_name} -f {filepath}'
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=env)
        
        if result.returncode != 0 and "ERROR" in result.stderr:
            raise Exception(f"PostgreSQL restore failed: {result.stderr}")
        
        return True
    
    async def restore_mongodb(self, filepath: str):
        mongo_url = settings.mongo_url
        mongo_db_name = settings.MONGO_DB
        
        print(f"Restoring MongoDB from: {filepath}")
        print(f"Target database: {mongo_db_name}")
        
        cmd = f'mongorestore --uri="{mongo_url}" --nsInclude="{mongo_db_name}.*" --archive={filepath} --gzip --drop'
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        print(f"Restore output:\n{result.stderr}")
        
        if result.returncode != 0 and "successfully" not in result.stderr.lower():
            raise Exception(f"MongoDB restore failed: {result.stderr}")
        
        import pymongo
        client = pymongo.MongoClient(mongo_url)
        db = client[mongo_db_name]
        count = db.reviews.count_documents({})
        print(f"Restored {count} documents to {mongo_db_name}.reviews")
        client.close()
        
        return True
    
    async def create_backup(self, data: BackupCreate, admin_id: int) -> BackupResponse:
        operation_id = self._generate_operation_id("backup")
        
        backup_doc = {
            "operationId": operation_id,
            "backupType": data.backupType.value,
            "status": OperationStatusEnum.in_progress.value,
            "url": None,
            "filePath": None,
            "size": None,
            "tables": data.tables,
            "performedBy": admin_id,
            "startedAt": datetime.utcnow(),
            "completedAt": None,
            "errorMessage": None,
            "notes": data.notes
        }
        
        result = await self.backups_collection.insert_one(backup_doc)
        backup_id = str(result.inserted_id)
        
        try:
            if data.backupType == BackupTypeEnum.postgres:
                filepath, filename, size = await self.create_postgres_backup(data.tables)
            elif data.backupType == BackupTypeEnum.mongodb:
                filepath, filename, size = await self.create_mongodb_backup(data.tables)
            else:  # both
                pg_path, pg_name, pg_size = await self.create_postgres_backup()
                mongo_path, mongo_name, mongo_size = await self.create_mongodb_backup()
                filepath = [pg_path, mongo_path]
                filename = [pg_name, mongo_name]
                size = pg_size + mongo_size
            
            if isinstance(filepath, list):
                github_urls = []
                for fp, fn in zip(filepath, filename):
                    github_url = await self.upload_to_github(fp, fn)
                    github_urls.append(github_url)
                    os.remove(fp)
                github_url = ", ".join(github_urls)
            else:
                github_url = await self.upload_to_github(filepath, filename)
                os.remove(filepath)
            
            await self.backups_collection.update_one(
                {"_id": ObjectId(backup_id)},
                {"$set": {
                    "status": OperationStatusEnum.completed.value,
                    "url": github_url,
                    "filePath": filename,
                    "size": size,
                    "completedAt": datetime.utcnow()
                }}
            )
        
        except Exception as e:
            await self.backups_collection.update_one(
                {"_id": ObjectId(backup_id)},
                {"$set": {
                    "status": OperationStatusEnum.failed.value,
                    "errorMessage": str(e),
                    "completedAt": datetime.utcnow()
                }}
            )
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
        
        backup = await self.backups_collection.find_one({"_id": ObjectId(backup_id)})
        backup['id'] = str(backup.pop('_id'))
        
        return BackupResponse(**backup)
    
    async def restore_backup(self, data: RestoreCreate, admin_id: int) -> RestoreResponse:
        if not ObjectId.is_valid(data.backupId):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid backup ID")
        
        backup = await self.backups_collection.find_one({"_id": ObjectId(data.backupId)})
        if not backup:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Backup not found")
        
        if backup['status'] != OperationStatusEnum.completed.value:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Backup is not completed")
        
        operation_id = self._generate_operation_id("restore")
        
        restore_doc = {
            "operationId": operation_id,
            "backupType": data.restoreType.value,
            "status": OperationStatusEnum.in_progress.value,
            "sourceBackupId": data.backupId,
            "sourceUrl": backup['url'],
            "performedBy": admin_id,
            "startedAt": datetime.utcnow(),
            "completedAt": None,
            "errorMessage": None,
            "notes": data.notes
        }
        
        result = await self.restores_collection.insert_one(restore_doc)
        restore_id = str(result.inserted_id)
        
        try:
            urls = backup['url'].split(", ") if ", " in backup['url'] else [backup['url']]
            filenames = backup['filePath'] if isinstance(backup['filePath'], list) else [backup['filePath']]
            
            if data.restoreType == BackupTypeEnum.postgres:
                filepath = await self.download_from_github(urls[0], filenames[0])
                await self.restore_postgres(filepath)
                os.remove(filepath)
            
            elif data.restoreType == BackupTypeEnum.mongodb:
                idx = 1 if len(urls) > 1 else 0
                filepath = await self.download_from_github(urls[idx], filenames[idx])
                await self.restore_mongodb(filepath)
                os.remove(filepath)
            
            else:  # both
                for url, filename in zip(urls, filenames):
                    filepath = await self.download_from_github(url, filename)
                    
                    if filename.endswith('.sql'):
                        await self.restore_postgres(filepath)
                    else:  # .archive.gz
                        await self.restore_mongodb(filepath)
                    
                    os.remove(filepath)
            
            await self.restores_collection.update_one(
                {"_id": ObjectId(restore_id)},
                {"$set": {
                    "status": OperationStatusEnum.completed.value,
                    "completedAt": datetime.utcnow()
                }}
            )
        
        except Exception as e:
            await self.restores_collection.update_one(
                {"_id": ObjectId(restore_id)},
                {"$set": {
                    "status": OperationStatusEnum.failed.value,
                    "errorMessage": str(e),
                    "completedAt": datetime.utcnow()
                }}
            )
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
        
        restore = await self.restores_collection.find_one({"_id": ObjectId(restore_id)})
        restore['id'] = str(restore.pop('_id'))
        
        return RestoreResponse(**restore)
    
    async def list_backups(self, limit: int = 50) -> List[BackupResponse]:
        cursor = self.backups_collection.find().sort("startedAt", -1).limit(limit)
        backups = []
        
        async for backup in cursor:
            backup['id'] = str(backup.pop('_id'))
            backups.append(BackupResponse(**backup))
        
        return backups
    
    async def list_restores(self, limit: int = 50) -> List[RestoreResponse]:
        cursor = self.restores_collection.find().sort("startedAt", -1).limit(limit)
        restores = []
        
        async for restore in cursor:
            restore['id'] = str(restore.pop('_id'))
            restores.append(RestoreResponse(**restore))
        
        return restores
    
    async def get_backup(self, backup_id: str) -> BackupResponse:
        if not ObjectId.is_valid(backup_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid backup ID")
        
        backup = await self.backups_collection.find_one({"_id": ObjectId(backup_id)})
        
        if not backup:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Backup not found")
        
        backup['id'] = str(backup.pop('_id'))
        return BackupResponse(**backup)
    
    async def delete_backup(self, backup_id: str):
        if not ObjectId.is_valid(backup_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid backup ID")
        
        await self.backups_collection.delete_one({"_id": ObjectId(backup_id)})
        return {"message": "Backup deleted"}
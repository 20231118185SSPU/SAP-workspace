# -*- coding: utf-8 -*-
"""
zotero_extract.py
从Zotero SQLite数据库提取文献元数据。
用法: python zotero_extract.py [collection_id_or_name] [db_path] [output_json_path]
"""
import sqlite3, sys, json, shutil, os, glob

def open_zotero_db(db_path):
    """尝试打开Zotero数据库（主库或备份）"""
    candidates = [db_path, db_path + ".bak", db_path + ".1.bak"]
    for src in candidates:
        if not os.path.exists(src):
            continue
        tmp = src + ".tmp_extract"
        try:
            shutil.copy(src, tmp)
            return sqlite3.connect(f"file:{tmp}?mode=ro", uri=True)
        except Exception:
            continue
    return None

def get_item_data(conn, item_id):
    """获取单篇文献的所有字段数据"""
    cur2 = conn.execute("""
        SELECT id.fieldID, v.value
        FROM itemData id
        JOIN itemDataValues v ON v.valueID = id.valueID
        WHERE id.itemID = ?
    """, (item_id,))
    data = {}
    FIELD_NAMES = {1:'title', 2:'abstractNote', 6:'date', 8:'DOI',
                   10:'url', 35:'pages', 41:'publicationTitle', 44:'ISSN'}
    for fid, val in cur2.fetchall():
        fname = FIELD_NAMES.get(fid, f'field_{fid}')
        data[fname] = val
    return data

def get_creators(conn, item_id):
    """获取作者列表"""
    rows = conn.execute("""
        SELECT c.firstName, c.lastName
        FROM itemCreators ic
        JOIN creators c ON c.creatorID = ic.creatorID
        WHERE ic.itemID = ?
        ORDER BY ic.orderIndex
    """, (item_id,)).fetchall()
    authors = []
    for first, last in rows:
        if last:
            name = f"{last}, {first}" if first else last
        else:
            name = first or ""
        authors.append(name)
    return "; ".join(authors)

def get_storage_key(conn, item_id):
    """获取附件storage key"""
    row = conn.execute("""
        SELECT a.path FROM itemAttachments a WHERE a.itemID = ?
        LIMIT 1
    """, (item_id,)).fetchone()
    return row[0] if row else None

def list_collections(conn):
    """列出所有收藏集"""
    cur = conn.execute("""
        SELECT c.collectionID, c.parentCollectionID, c.collectionName,
               (SELECT COUNT(*) FROM collectionItems ci WHERE ci.collectionID = c.collectionID) as item_count
        FROM collections c
        ORDER BY c.collectionName
    """)
    return [{"collectionID": cid, "parentID": pid,
              "name": name, "itemCount": cnt}
             for cid, pid, name, cnt in cur.fetchall()]

def extract_by_collection(conn, collection_id):
    """提取指定collection中的所有文献"""
    cur = conn.execute("""
        SELECT i.itemID, i.key, i.itemTypeID, i.dateAdded
        FROM items i
        JOIN collectionItems ci ON ci.itemID = i.itemID AND ci.collectionID = ?
        ORDER BY i.dateAdded DESC
    """, (collection_id,))
    results = []
    for item_id, key, type_id, date_added in cur.fetchall():
        data = get_item_data(conn, item_id)
        authors = get_creators(conn, item_id)
        storage_key = get_storage_key(conn, item_id)
        type_name = conn.execute(
            "SELECT typeName FROM itemTypes WHERE itemTypeID = ?",
            (type_id,)).fetchone()
        results.append({
            "itemID": item_id,
            "key": key,
            "type": type_name[0] if type_name else "unknown",
            "title": data.get('title', ''),
            "authors": authors,
            "year": data.get('date', '')[:4],
            "journal": data.get('publicationTitle', ''),
            "doi": data.get('DOI', ''),
            "abstract": data.get('abstractNote', ''),
            "url": data.get('url', ''),
            "pages": data.get('pages', ''),
            "storageKey": storage_key,
            "dateAdded": date_added,
        })
    return results

def main():
    # 参数解析
    args = sys.argv[1:]
    if len(args) < 1:
        print("用法: python zotero_extract.py <collection_id_or_name> [db_path] [output_json_path]")
        print("  collection_id_or_name: 数字collection ID 或 'list' 列出所有收藏集")
        print("  db_path: Zotero数据库路径（默认: 自动查找）")
        sys.exit(1)

    col_arg = args[0]

    # 查找Zotero数据库
    if len(args) >= 2:
        db_path = args[1]
    else:
        # 尝试常见路径
        import getpass
        user = getpass.getuser()
        candidates = [
            os.path.join(os.path.expanduser(f"~"), "Zotero", "zotero.sqlite"),
            f"C:\\Users\\{user}\\Zotero\\zotero.sqlite",
            os.path.expanduser("~/.zotero/zotero.sqlite"),
        ]
        db_path = None
        for p in candidates:
            if os.path.exists(p):
                db_path = p
                break
        if not db_path:
            print("ERROR: Zotero数据库未找到，请手动指定路径", file=sys.stderr)
            sys.exit(1)

    conn = open_zotero_db(db_path)
    if not conn:
        print(f"ERROR: 无法打开数据库 {db_path}", file=sys.stderr)
        sys.exit(1)

    try:
        if col_arg.lower() == 'list':
            # 列出所有收藏集
            cols = list_collections(conn)
            print(json.dumps({"collections": cols}, ensure_ascii=False, indent=2))
        else:
            # 提取指定collection
            try:
                col_id = int(col_arg)
            except ValueError:
                print(f"ERROR: collection_id_or_name应为数字或'list'，得到: {col_arg}", file=sys.stderr)
                sys.exit(1)
            results = extract_by_collection(conn, col_id)
            output = {"collectionID": col_id, "count": len(results), "items": results}
            if len(args) >= 3:
                out_path = args[2]
                with open(out_path, 'w', encoding='utf-8') as f:
                    json.dump(output, f, ensure_ascii=False, indent=2)
                print(f"Saved {len(results)} items to {out_path}")
            else:
                print(json.dumps(output, ensure_ascii=False, indent=2))
    finally:
        conn.close()
        # 清理临时文件
        for f in glob.glob(db_path + "*.tmp_extract"):
            try: os.unlink(f)
            except: pass

if __name__ == "__main__":
    main()

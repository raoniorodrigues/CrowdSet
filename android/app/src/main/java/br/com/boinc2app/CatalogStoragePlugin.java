package br.com.boinc2app;

import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.security.SecureRandom;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;
import android.util.Base64;
import java.text.Normalizer;
import java.util.Locale;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import android.view.WindowManager;

@CapacitorPlugin(name = "CatalogStorage")
public class CatalogStoragePlugin extends Plugin {
    private volatile String activeAdminToken = "";
    private static final int ADMIN_ITERATIONS = 120000;
    @PluginMethod public void getAdminStatus(PluginCall call){CatalogDatabase h=new CatalogDatabase(getContext());String hash=preference(h.getReadableDatabase(),"admin_pin_hash");h.close();call.resolve(new JSObject().put("configured",hash!=null));}
    @PluginMethod public void configureAdmin(PluginCall call) {
        String pin=call.getString("pin",""); if(!pin.matches("[0-9]{6,12}")){call.reject("PIN deve ter de 6 a 12 dígitos");return;}
        CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getWritableDatabase();
        if(preference(db,"admin_pin_hash")!=null){h.close();call.reject("PIN administrativo já configurado");return;}
        byte[] salt=new byte[16];new SecureRandom().nextBytes(salt);String hash=derivePin(pin,salt);
        db.execSQL("INSERT OR REPLACE INTO preferences(key,value,updated_at) VALUES('admin_pin_salt',?,strftime('%s','now'))",new Object[]{Base64.encodeToString(salt,Base64.NO_WRAP)});
        db.execSQL("INSERT OR REPLACE INTO preferences(key,value,updated_at) VALUES('admin_pin_hash',?,strftime('%s','now'))",new Object[]{hash});h.close();String token=newAdminToken();activeAdminToken=token;call.resolve(new JSObject().put("token",token));
    }
    @PluginMethod public void changeAdminPin(PluginCall call){if(!requireAdmin(call))return;String pin=call.getString("pin","");if(!pin.matches("[0-9]{6,12}")){call.reject("PIN deve ter de 6 a 12 dígitos");return;}byte[] salt=new byte[16];new SecureRandom().nextBytes(salt);CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getWritableDatabase();db.execSQL("INSERT OR REPLACE INTO preferences(key,value,updated_at) VALUES('admin_pin_salt',?,strftime('%s','now'))",new Object[]{Base64.encodeToString(salt,Base64.NO_WRAP)});db.execSQL("INSERT OR REPLACE INTO preferences(key,value,updated_at) VALUES('admin_pin_hash',?,strftime('%s','now'))",new Object[]{derivePin(pin,salt)});h.close();String token=newAdminToken();activeAdminToken=token;call.resolve(new JSObject().put("token",token));}
    @PluginMethod public void authorizeAdmin(PluginCall call) {
        String pin=call.getString("pin","");CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getReadableDatabase();String salt=preference(db,"admin_pin_salt"),expected=preference(db,"admin_pin_hash");
        boolean ok=salt!=null&&expected!=null&&constantTimeEquals(expected,derivePin(pin,Base64.decode(salt,Base64.NO_WRAP)));h.close();if(ok){String token=newAdminToken();activeAdminToken=token;call.resolve(new JSObject().put("token",token));}else call.reject("Acesso administrativo negado");
    }
    @PluginMethod public void revokeAdmin(PluginCall call){activeAdminToken="";call.resolve();}
    @PluginMethod public void getSavedTone(PluginCall call){String song=call.getString("songId"),set=call.getString("setlistId");if(song==null){call.reject("songId obrigatório");return;}CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getReadableDatabase();int offset=0;
        try(Cursor c=db.rawQuery("SELECT default_tone_offset FROM songs WHERE id=? OR legacy_id=? LIMIT 1",new String[]{song,song})){if(c.moveToFirst())offset=c.getInt(0);else{h.close();call.reject("Cifra não encontrada");return;}}
        if(set!=null)try(Cursor c=db.rawQuery("SELECT semitones FROM setlist_song_tones WHERE setlist_id=? AND song_id=?",new String[]{set,song})){if(c.moveToFirst())offset=c.getInt(0);}
        h.close();call.resolve(new JSObject().put("semitones",offset));
    }
    @PluginMethod public void saveSongTone(PluginCall call){if(!requireAdmin(call))return;String song=call.getString("songId");int n=call.getInt("semitones",0);if(song==null){call.reject("songId obrigatório");return;}CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getWritableDatabase();boolean found;try(Cursor c=db.rawQuery("SELECT 1 FROM songs WHERE id=? OR legacy_id=? LIMIT 1",new String[]{song,song})){found=c.moveToFirst();}if(found)db.execSQL("UPDATE songs SET default_tone_offset=? WHERE id=? OR legacy_id=?",new Object[]{n,song,song});h.close();if(!found)call.reject("Cifra não encontrada");else call.resolve();}
    @PluginMethod public void saveSetlistTone(PluginCall call){if(!requireAdmin(call))return;String set=call.getString("setlistId"),song=call.getString("songId");int n=call.getInt("semitones",0);if(set==null||song==null){call.reject("Repertório e música obrigatórios");return;}CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getWritableDatabase();try(Cursor c=db.rawQuery("SELECT 1 FROM setlists WHERE id=?",new String[]{set})){if(!c.moveToFirst()){h.close();call.reject("Repertório não encontrado");return;}}try(Cursor c=db.rawQuery("SELECT 1 FROM songs WHERE id=? OR legacy_id=? LIMIT 1",new String[]{song,song})){if(!c.moveToFirst()){h.close();call.reject("Cifra não encontrada");return;}}
        db.execSQL("INSERT OR REPLACE INTO setlist_song_tones(setlist_id,song_id,semitones,updated_at) VALUES(?,?,?,strftime('%s','now'))",new Object[]{set,song,n});h.close();call.resolve();
    }
    private boolean requireAdmin(PluginCall call){String supplied=call.getString("adminToken","");if(!activeAdminToken.isEmpty()&&constantTimeEquals(activeAdminToken,supplied))return true;call.reject("Alteração persistente exige autenticação ADM");return false;}
    private String newAdminToken(){byte[] token=new byte[32];new SecureRandom().nextBytes(token);return Base64.encodeToString(token,Base64.URL_SAFE|Base64.NO_WRAP|Base64.NO_PADDING);}
    private String preference(SQLiteDatabase db,String key){try(Cursor c=db.rawQuery("SELECT value FROM preferences WHERE key=?",new String[]{key})){return c.moveToFirst()?c.getString(0):null;}}
    private String derivePin(String pin,byte[] salt){try{PBEKeySpec spec=new PBEKeySpec(pin.toCharArray(),salt,ADMIN_ITERATIONS,256);byte[] bytes=SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();spec.clearPassword();return Base64.encodeToString(bytes,Base64.NO_WRAP);}catch(Exception e){throw new IllegalStateException("Falha ao validar PIN ADM",e);}}
    private boolean constantTimeEquals(String a,String b){return java.security.MessageDigest.isEqual(a.getBytes(java.nio.charset.StandardCharsets.UTF_8),b.getBytes(java.nio.charset.StandardCharsets.UTF_8));}
    @PluginMethod public void getSummary(PluginCall call) {
        CatalogDatabase helper = new CatalogDatabase(getContext()); SQLiteDatabase db = helper.getReadableDatabase();
        JSObject result = new JSObject(); result.put("songsCount", count(db,"songs")); result.put("setlistsCount",count(db,"setlists"));
        JSArray recent = new JSArray();
        try(Cursor c=db.rawQuery("SELECT id,name FROM setlists WHERE last_used_at IS NOT NULL ORDER BY last_used_at DESC LIMIT 3",null)) {
            while(c.moveToNext()){JSObject row=new JSObject();row.put("id",c.getString(0));row.put("name",c.getString(1));recent.put(row);}
        }
        result.put("recentSetlists",recent); helper.close(); call.resolve(result);
    }
    @PluginMethod public void searchSongs(PluginCall call) {
        String query=normalizeSearch(call.getString("query","")); int limit=Math.min(100,Math.max(1,call.getInt("limit",50))); int offset=Math.max(0,call.getInt("offset",0));
        CatalogDatabase h=new CatalogDatabase(getContext());
        try{SQLiteDatabase db=h.getReadableDatabase();JSArray rows=new JSArray();String base="SELECT s.id,s.title,COALESCE(s.artist,''),COALESCE(s.original_key,''),(SELECT COUNT(*) FROM song_pages p WHERE p.song_id=s.id)";String sql;String[] args;
            if(query.isEmpty()){sql=base+" FROM songs s ORDER BY s.title COLLATE NOCASE LIMIT ? OFFSET ?";args=new String[]{""+limit,""+offset};}
            else{String escaped=query.replace("\\","\\\\").replace("%","\\%").replace("_","\\_");String like="%"+escaped+"%";
                sql=base+" FROM songs s WHERE s.title_search LIKE ? ESCAPE '\\' ORDER BY CASE WHEN s.title_search=? THEN 0 WHEN s.title_search LIKE ? ESCAPE '\\' THEN 1 WHEN instr(' '||s.title_search||' ',' '||?||' ')>0 THEN 2 ELSE 3 END,s.title COLLATE NOCASE LIMIT ? OFFSET ?";
                args=new String[]{like,query,escaped+"%",query,""+limit,""+offset};}
            try(Cursor c=db.rawQuery(sql,args)){while(c.moveToNext()){JSObject r=new JSObject();r.put("id",c.getString(0));r.put("title",c.getString(1));r.put("artist",c.getString(2));r.put("originalKey",c.getString(3));r.put("pageCount",c.getInt(4));rows.put(r);}}JSObject out=new JSObject();out.put("items",rows);out.put("hasMore",rows.length()==limit);h.close();call.resolve(out);
        }catch(Exception e){android.util.Log.e("CatalogStorage","SQLite search failed",e);h.close();call.reject("Falha na busca local: "+e.getMessage(),e);}
    }
    private static String normalizeSearch(String value){String normalized=Normalizer.normalize(value==null?"":value,Normalizer.Form.NFD).replaceAll("\\p{M}+","").toLowerCase(Locale.ROOT);return normalized.trim().replaceAll("\\s+"," ");}
    @PluginMethod public void setKeepScreenOn(PluginCall call){boolean enabled=call.getBoolean("enabled",false);getActivity().runOnUiThread(()->{if(enabled)getActivity().getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);else getActivity().getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);call.resolve();});}
    @PluginMethod public void getSongs(PluginCall call){JSArray requested=call.getArray("songIds");if(requested==null){call.reject("songIds obrigatório");return;}ArrayList<String> ids=new ArrayList<>();try{for(int i=0;i<requested.length();i++){String id=requested.getString(i);if(id!=null&&!ids.contains(id))ids.add(id);}}catch(Exception e){call.reject("IDs de música inválidos",e);return;}if(ids.isEmpty()){call.resolve(new JSObject().put("items",new JSArray()));return;}CatalogDatabase h=new CatalogDatabase(getContext());try{SQLiteDatabase db=h.getReadableDatabase();String marks=String.join(",",java.util.Collections.nCopies(ids.size(),"?"));String[] args=ids.toArray(new String[0]);Map<String,JSObject> songs=new HashMap<>();Map<String,JSArray> pages=new HashMap<>();try(Cursor c=db.rawQuery("SELECT id,title,COALESCE(artist,''),COALESCE(original_key,'') FROM songs WHERE id IN ("+marks+")",args)){while(c.moveToNext()){JSObject s=new JSObject();s.put("id",c.getString(0));s.put("title",c.getString(1));s.put("artist",c.getString(2));s.put("originalKey",c.getString(3));JSArray p=new JSArray();s.put("pages",p);songs.put(c.getString(0),s);pages.put(c.getString(0),p);}}try(Cursor c=db.rawQuery("SELECT song_id,page_number,page_total,normalized_content FROM song_pages WHERE song_id IN ("+marks+") ORDER BY song_id,page_number",args)){while(c.moveToNext()){JSObject p=new JSObject();p.put("pageNumber",c.getInt(1));p.put("pageTotal",c.getInt(2));p.put("content",c.getString(3));JSArray dest=pages.get(c.getString(0));if(dest!=null)dest.put(p);}}JSArray out=new JSArray();for(String id:ids){JSObject s=songs.get(id);if(s!=null)out.put(s);}h.close();call.resolve(new JSObject().put("items",out));}catch(Exception e){android.util.Log.e("CatalogStorage","Failed to preload presentation",e);h.close();call.reject("Falha ao preparar repertório",e);}}
    @PluginMethod public void getSetlists(PluginCall call){CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getReadableDatabase();JSArray a=new JSArray();
        try(Cursor c=db.rawQuery("SELECT s.id,s.name,(SELECT COUNT(*) FROM setlist_items i WHERE i.setlist_id=s.id) FROM setlists s ORDER BY s.name COLLATE NOCASE",null)){while(c.moveToNext()){JSObject r=new JSObject();r.put("id",c.getString(0));r.put("name",c.getString(1));r.put("itemCount",c.getInt(2));a.put(r);}}
        h.close();call.resolve(new JSObject().put("items",a));}
    @PluginMethod public void getSetlistItems(PluginCall call){String id=call.getString("setlistId");if(id==null){call.reject("setlistId obrigatório");return;}CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getReadableDatabase();JSArray a=new JSArray();
        try(Cursor c=db.rawQuery("SELECT i.id,i.position,i.song_id,s.title,COALESCE(s.original_key,''),(SELECT COUNT(*) FROM song_pages p WHERE p.song_id=s.id) FROM setlist_items i JOIN songs s ON s.id=i.song_id WHERE i.setlist_id=? ORDER BY i.position",new String[]{id})){while(c.moveToNext()){JSObject r=new JSObject();r.put("itemId",c.getString(0));r.put("position",c.getInt(1));r.put("id",c.getString(2));r.put("songId",c.getString(2));r.put("title",c.getString(3));r.put("originalKey",c.getString(4));r.put("pageCount",c.getInt(5));a.put(r);}}
        db.execSQL("UPDATE setlists SET last_used_at=strftime('%s','now') WHERE id=?",new Object[]{id});h.close();call.resolve(new JSObject().put("items",a));}
    @PluginMethod public void getSong(PluginCall call){String id=call.getString("songId");if(id==null){call.reject("songId obrigatório");return;}CatalogDatabase h=new CatalogDatabase(getContext());SQLiteDatabase db=h.getReadableDatabase();JSObject out=new JSObject();
        try(Cursor c=db.rawQuery("SELECT id,title,COALESCE(artist,''),COALESCE(original_key,''),original_content FROM songs WHERE id=? OR legacy_id=? LIMIT 1",new String[]{id,id})){if(!c.moveToFirst()){h.close();call.reject("Cifra não encontrada");return;}out.put("id",c.getString(0));out.put("title",c.getString(1));out.put("artist",c.getString(2));out.put("originalKey",c.getString(3));out.put("originalContent",c.getString(4));}
        JSArray pages=new JSArray();try(Cursor c=db.rawQuery("SELECT page_number,page_total,normalized_content FROM song_pages WHERE song_id=? ORDER BY page_number",new String[]{id})){while(c.moveToNext()){JSObject p=new JSObject();p.put("pageNumber",c.getInt(0));p.put("pageTotal",c.getInt(1));p.put("content",c.getString(2));pages.put(p);}}out.put("pages",pages);h.close();call.resolve(out);}
    private int count(SQLiteDatabase d,String table){try(Cursor c=d.rawQuery("SELECT COUNT(*) FROM "+table,null)){return c.moveToFirst()?c.getInt(0):0;}}

    private static final class CatalogDatabase extends SQLiteOpenHelper {
        static final String NAME="boinc2app.db"; static final int VERSION=4; final Context context;
        CatalogDatabase(Context c){super(c,NAME,null,VERSION);context=c;}
        @Override public void onCreate(SQLiteDatabase d){createSchema(d);}
        @Override public void onUpgrade(SQLiteDatabase d,int old,int current){
            if(old<2){d.beginTransaction();try{
                d.execSQL("ALTER TABLE songs RENAME TO songs_v1");d.execSQL("ALTER TABLE setlists RENAME TO setlists_v1");createSchema(d);
                d.execSQL("INSERT OR IGNORE INTO songs(id,legacy_id,title,artist,original_key,original_content,normalized_content,source_filename,content_hash,revision,created_at,updated_at) SELECT id,id,title,artist,NULL,raw_source,raw_source,NULL,'',1,0,0 FROM songs_v1");
                d.execSQL("INSERT OR IGNORE INTO setlists(id,legacy_directory,name,created_at,updated_at) SELECT id,id,name,created_at,created_at FROM setlists_v1");
                d.execSQL("DROP TABLE songs_v1");d.execSQL("DROP TABLE setlists_v1");d.setTransactionSuccessful();
            }finally{d.endTransaction();}}
            if(old<3){d.beginTransaction();try{if(!hasColumn(d,"songs","default_tone_offset"))d.execSQL("ALTER TABLE songs ADD COLUMN default_tone_offset INTEGER NOT NULL DEFAULT 0");d.execSQL("CREATE TABLE IF NOT EXISTS setlist_song_tones(setlist_id TEXT NOT NULL REFERENCES setlists(id) ON DELETE CASCADE,song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,semitones INTEGER NOT NULL DEFAULT 0,updated_at INTEGER NOT NULL,PRIMARY KEY(setlist_id,song_id))");d.execSQL("UPDATE setlist_items SET transpose_semitones=0,performance_key=NULL");d.execSQL("INSERT OR REPLACE INTO schema_migrations VALUES(3,strftime('%s','now'),'Administrator-managed tone defaults')");d.setTransactionSuccessful();}finally{d.endTransaction();}}
            if(old<4){d.beginTransaction();try{if(!hasColumn(d,"songs","title_search"))d.execSQL("ALTER TABLE songs ADD COLUMN title_search TEXT NOT NULL DEFAULT ''");if(!hasColumn(d,"songs","artist_search"))d.execSQL("ALTER TABLE songs ADD COLUMN artist_search TEXT NOT NULL DEFAULT ''");try(Cursor c=d.rawQuery("SELECT id,title,COALESCE(artist,'') FROM songs",null)){while(c.moveToNext())d.execSQL("UPDATE songs SET title_search=?,artist_search=? WHERE id=?",new Object[]{normalizeSearch(c.getString(1)),normalizeSearch(c.getString(2)),c.getString(0)});}d.execSQL("CREATE INDEX IF NOT EXISTS idx_songs_title_search ON songs(title_search)");d.execSQL("CREATE INDEX IF NOT EXISTS idx_songs_artist_search ON songs(artist_search)");d.execSQL("INSERT OR REPLACE INTO schema_migrations VALUES(4,strftime('%s','now'),'Search normalization and ranked offline lookup')");d.setTransactionSuccessful();}finally{d.endTransaction();}}
        }
        @Override public void onOpen(SQLiteDatabase d){super.onOpen(d);d.execSQL("PRAGMA foreign_keys=ON");ensureSeed(d);}
        private void ensureSeed(SQLiteDatabase db){
            try(Cursor c=db.rawQuery("SELECT 1 FROM seed_imports WHERE source_version='nc2-legacy-v1' LIMIT 1",null)){if(c.moveToFirst())return;}
            File temp=new File(context.getCacheDir(),"nc2-seed.db");
            try(InputStream in=context.getAssets().open("databases/nc2-seed.db");FileOutputStream out=new FileOutputStream(temp)) {byte[] b=new byte[32768];int n;while((n=in.read(b))>0)out.write(b,0,n);}catch(Exception e){throw new IllegalStateException("Não foi possível ler acervo offline embarcado",e);}
            db.execSQL("ATTACH DATABASE ? AS seed",new Object[]{temp.getAbsolutePath()});db.beginTransaction();
            try{
                for(String table:new String[]{"songs","song_pages","song_versions","setlists","setlist_items","setlist_song_tones","attachments","preferences","songs_fts","schema_migrations"}){
                    String cols=columns(db,table);db.execSQL("INSERT OR IGNORE INTO main."+table+"("+cols+") SELECT "+cols+" FROM seed."+table);
                }
                db.execSQL("INSERT OR IGNORE INTO seed_imports SELECT * FROM seed.seed_imports");db.setTransactionSuccessful();
            }finally{db.endTransaction();db.execSQL("DETACH DATABASE seed");temp.delete();}
        }
        private String columns(SQLiteDatabase db,String table){StringBuilder s=new StringBuilder();try(Cursor c=db.rawQuery("PRAGMA table_info("+table+")",null)){while(c.moveToNext()){if(s.length()>0)s.append(',');s.append(c.getString(1));}}return s.toString();}
        private static void createSchema(SQLiteDatabase d){
            d.execSQL("CREATE TABLE IF NOT EXISTS songs(id TEXT PRIMARY KEY NOT NULL,legacy_id TEXT UNIQUE,title TEXT NOT NULL,title_search TEXT NOT NULL DEFAULT '',artist TEXT,artist_search TEXT NOT NULL DEFAULT '',original_key TEXT,default_tone_offset INTEGER NOT NULL DEFAULT 0,original_content TEXT NOT NULL,normalized_content TEXT NOT NULL,source_filename TEXT,content_hash TEXT NOT NULL,revision INTEGER NOT NULL DEFAULT 1,created_at INTEGER NOT NULL,updated_at INTEGER NOT NULL)");
            d.execSQL("CREATE TABLE IF NOT EXISTS song_pages(id TEXT PRIMARY KEY NOT NULL,song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,page_number INTEGER NOT NULL,page_total INTEGER NOT NULL,source_title TEXT NOT NULL,original_content TEXT NOT NULL,normalized_content TEXT NOT NULL,music_ast_json TEXT NOT NULL,content_hash TEXT NOT NULL,UNIQUE(song_id,page_number))");
            d.execSQL("CREATE TABLE IF NOT EXISTS song_versions(id TEXT PRIMARY KEY NOT NULL,song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,revision INTEGER NOT NULL,original_content TEXT NOT NULL,normalized_content TEXT NOT NULL,content_hash TEXT NOT NULL,created_at INTEGER NOT NULL,UNIQUE(song_id,revision))");
            d.execSQL("CREATE TABLE IF NOT EXISTS setlists(id TEXT PRIMARY KEY NOT NULL,legacy_directory TEXT UNIQUE,name TEXT NOT NULL,created_at INTEGER NOT NULL,updated_at INTEGER NOT NULL,last_used_at INTEGER)");
            d.execSQL("CREATE TABLE IF NOT EXISTS setlist_items(id TEXT PRIMARY KEY NOT NULL,setlist_id TEXT NOT NULL REFERENCES setlists(id) ON DELETE CASCADE,song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE RESTRICT,position INTEGER NOT NULL,transpose_semitones INTEGER NOT NULL DEFAULT 0,performance_key TEXT,UNIQUE(setlist_id,position))");
            d.execSQL("CREATE TABLE IF NOT EXISTS setlist_song_tones(setlist_id TEXT NOT NULL REFERENCES setlists(id) ON DELETE CASCADE,song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,semitones INTEGER NOT NULL DEFAULT 0,updated_at INTEGER NOT NULL,PRIMARY KEY(setlist_id,song_id))");
            d.execSQL("CREATE TABLE IF NOT EXISTS attachments(id TEXT PRIMARY KEY NOT NULL,song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,page_id TEXT REFERENCES song_pages(id) ON DELETE CASCADE,file_path TEXT NOT NULL,mime_type TEXT NOT NULL,sha256 TEXT NOT NULL)");
            d.execSQL("CREATE TABLE IF NOT EXISTS seed_imports(id TEXT PRIMARY KEY NOT NULL,source_version TEXT NOT NULL,source_hash TEXT NOT NULL,imported_at INTEGER NOT NULL,status TEXT NOT NULL)");
            d.execSQL("CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY NOT NULL,applied_at INTEGER NOT NULL,description TEXT NOT NULL)");
            d.execSQL("CREATE TABLE IF NOT EXISTS preferences(key TEXT PRIMARY KEY NOT NULL,value TEXT NOT NULL,updated_at INTEGER NOT NULL)");
            d.execSQL("CREATE INDEX IF NOT EXISTS idx_songs_title ON songs(title COLLATE NOCASE)");d.execSQL("CREATE INDEX IF NOT EXISTS idx_songs_title_search ON songs(title_search)");d.execSQL("CREATE INDEX IF NOT EXISTS idx_songs_artist_search ON songs(artist_search)");d.execSQL("CREATE INDEX IF NOT EXISTS idx_song_pages_song_order ON song_pages(song_id,page_number)");d.execSQL("CREATE INDEX IF NOT EXISTS idx_setlist_items_order ON setlist_items(setlist_id,position)");d.execSQL("CREATE VIRTUAL TABLE IF NOT EXISTS songs_fts USING fts4(song_id,title,artist,content,tokenize=unicode61)");
        }
        private boolean hasColumn(SQLiteDatabase d,String table,String column){try(Cursor c=d.rawQuery("PRAGMA table_info("+table+")",null)){while(c.moveToNext())if(column.equals(c.getString(1)))return true;}return false;}
    }
}

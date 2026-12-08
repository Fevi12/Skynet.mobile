package no.skynet.mobile;

import android.app.Activity;
import android.content.Intent;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.provider.OpenableColumns;
import android.view.View;
import android.widget.*;
import java.io.InputStream;
import java.security.MessageDigest;
import java.util.Locale;

public class EvidenceIntakeActivity extends Activity {
  private static final int PICK_FILE=7104;
  private static final long MAX_BYTES=2L*1024L*1024L*1024L;
  private EvidenceDb helper;
  private LinearLayout root;
  private TextView output;
  private final int bg=Color.rgb(5,12,22), panel=Color.rgb(17,29,43);
  private int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
  private TextView label(String s,int size){TextView t=new TextView(this);t.setText(s);t.setTextColor(Color.WHITE);t.setTextSize(size);t.setPadding(dp(6),dp(8),dp(6),dp(8));return t;}
  private Button button(String s,Runnable r){Button b=new Button(this);b.setText(s);b.setAllCaps(false);b.setOnClickListener(v->r.run());return b;}
  @Override public void onCreate(Bundle state){super.onCreate(state);helper=new EvidenceDb();build();}
  private void build(){
    root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(dp(16),dp(12),dp(16),dp(20));root.setBackgroundColor(bg);
    root.addView(label("SKYNET // EVIDENCE INTAKE",23));
    root.addView(label("Velg én fil selv · SHA-256 · ingen opplasting · originalen endres ikke",12));
    root.addView(button("Tilbake",this::finish));
    root.addView(button("＋ Velg fil og beregn SHA-256",()->{
      Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType("*/*");i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
      startActivityForResult(i,PICK_FILE);
    }));
    output=label("Ingen filer analysert ennå.",14);output.setBackgroundColor(panel);root.addView(output,new LinearLayout.LayoutParams(-1,-2));
    root.addView(label("LOKAL BEVISMANIFEST",18));
    root.addView(button("Oppdater",this::refresh));
    ScrollView sc=new ScrollView(this);sc.addView(root);setContentView(sc);refresh();
  }
  @Override protected void onActivityResult(int request,int result,Intent data){
    super.onActivityResult(request,result,data);
    if(request!=PICK_FILE||result!=RESULT_OK||data==null||data.getData()==null)return;
    Uri uri=data.getData();
    output.setText("Beregner SHA-256 lokalt …");
    new Thread(()->{
      try{
        String name=displayName(uri);MessageDigest digest=MessageDigest.getInstance("SHA-256");long size=0;
        try(InputStream in=getContentResolver().openInputStream(uri)){
          if(in==null)throw new IllegalStateException("Filen kunne ikke åpnes.");
          byte[] buffer=new byte[65536];int n;
          while((n=in.read(buffer))!=-1){size+=n;if(size>MAX_BYTES)throw new IllegalStateException("Filen er større enn 2 GB-grensen.");digest.update(buffer,0,n);}
        }
        StringBuilder hash=new StringBuilder();for(byte b:digest.digest())hash.append(String.format(Locale.US,"%02x",b));
        final String finalName=name,finalHash=hash.toString();final long finalSize=size;
        runOnUiThread(()->{
          try{
            android.content.ContentValues v=new android.content.ContentValues();v.put("file_name",finalName);v.put("sha256",finalHash);v.put("size_bytes",finalSize);v.put("created_at",System.currentTimeMillis());
            helper.getWritableDatabase().insertOrThrow("evidence",null,v);
            output.setText("Registrert lokalt\nFil: "+finalName+"\nStørrelse: "+finalSize+" bytes\nSHA-256: "+finalHash+"\n\nBare filnavn, størrelse og hash lagres. Filinnhold og full filsti lagres ikke.");
            refresh();
          }catch(Exception e){output.setText("Kunne ikke lagre manifestposten.");}
        });
      }catch(Exception e){runOnUiThread(()->output.setText("Analyse avbrutt: "+e.getMessage()));}
    }).start();
  }
  private String displayName(Uri uri){
    try(Cursor c=getContentResolver().query(uri,new String[]{OpenableColumns.DISPLAY_NAME},null,null,null)){
      if(c!=null&&c.moveToFirst())return c.getString(0);
    }catch(Exception ignored){}
    return "selected-file";
  }
  private void refresh(){
    StringBuilder text=new StringBuilder();
    try(Cursor c=helper.getReadableDatabase().rawQuery("SELECT file_name,size_bytes,sha256,created_at FROM evidence ORDER BY evidence_id DESC LIMIT 50",null)){
      if(!c.moveToFirst())text.append("Ingen registrerte filer.");
      else do{text.append(c.getString(0)).append("\n").append(c.getLong(1)).append(" bytes · ").append(c.getString(3)).append("\nSHA-256 ").append(c.getString(2)).append("\n\n");}while(c.moveToNext());
    }
    if(output!=null)output.setText(text.toString());
  }
  @Override protected void onDestroy(){if(helper!=null)helper.close();super.onDestroy();}
  private class EvidenceDb extends SQLiteOpenHelper{
    EvidenceDb(){super(EvidenceIntakeActivity.this,"skynet_evidence.db",null,1);}
    @Override public void onCreate(SQLiteDatabase db){db.execSQL("CREATE TABLE evidence(evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,file_name TEXT NOT NULL,size_bytes INTEGER NOT NULL,sha256 TEXT NOT NULL,created_at INTEGER NOT NULL)");}
    @Override public void onUpgrade(SQLiteDatabase db,int oldVersion,int newVersion){}
  }
}

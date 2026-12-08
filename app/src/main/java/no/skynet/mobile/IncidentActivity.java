package no.skynet.mobile;

import android.app.Activity;
import android.app.AlertDialog;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import android.graphics.Color;
import android.os.Bundle;
import android.widget.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;

public class IncidentActivity extends Activity {
  private final int bg=Color.rgb(5,12,22), panel=Color.rgb(17,29,43);
  private CasesDb helper;
  private EditText title, description;
  private Spinner severity;
  private TextView list;
  private int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
  private TextView label(String s,int size){TextView v=new TextView(this);v.setText(s);v.setTextColor(Color.WHITE);v.setTextSize(size);v.setPadding(dp(6),dp(8),dp(6),dp(8));return v;}
  private Button button(String s,Runnable action){Button b=new Button(this);b.setText(s);b.setAllCaps(false);b.setOnClickListener(v->action.run());return b;}
  private String now(){SimpleDateFormat f=new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSS'Z'",Locale.US);f.setTimeZone(TimeZone.getTimeZone("UTC"));return f.format(new Date());}
  @Override public void onCreate(Bundle state){super.onCreate(state);helper=new CasesDb();build();}
  private void build(){
    LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(dp(16),dp(12),dp(16),dp(20));root.setBackgroundColor(bg);
    root.addView(label("SKYNET // INCIDENT CASES",23));
    root.addView(label("Lokal saksbehandling · private app-data · ingen nettverksoverføring",12));
    root.addView(button("Tilbake",this::finish));
    title=new EditText(this);title.setSingleLine(true);title.setHint("Sakstittel");title.setTextColor(Color.WHITE);title.setHintTextColor(Color.LTGRAY);title.setBackgroundColor(panel);root.addView(title);
    description=new EditText(this);description.setHint("Beskrivelse / omfang (valgfritt)");description.setTextColor(Color.WHITE);description.setHintTextColor(Color.LTGRAY);description.setBackgroundColor(panel);root.addView(description,new LinearLayout.LayoutParams(-1,dp(90)));
    severity=new Spinner(this);severity.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"info","low","medium","high","critical"}));root.addView(severity);
    root.addView(button("＋ Opprett lokal sak",this::createCase));
    root.addView(label("SAKER OG HISTORIKK",18));
    list=label("",13);list.setBackgroundColor(panel);root.addView(list,new LinearLayout.LayoutParams(-1,-2));
    root.addView(button("Vis revisjonslogg",this::showAudit));
    root.addView(button("Oppdater",this::refresh));
    ScrollView scroll=new ScrollView(this);scroll.addView(root);setContentView(scroll);refresh();
  }
  private void createCase(){
    String name=title.getText().toString().trim(), desc=description.getText().toString().trim();
    if(name.isEmpty()){title.setError("Skriv en tittel");return;}
    if(name.length()>200||desc.length()>4000){Toast.makeText(this,"Teksten er for lang.",Toast.LENGTH_SHORT).show();return;}
    String id="SKY-"+Long.toHexString(System.currentTimeMillis()).toUpperCase(Locale.ROOT);
    String time=now(), sev=String.valueOf(severity.getSelectedItem());
    SQLiteDatabase db=helper.getWritableDatabase();db.beginTransaction();
    try{
      android.content.ContentValues row=new android.content.ContentValues();row.put("case_id",id);row.put("title",name);row.put("description",desc);row.put("severity",sev);row.put("status","new");row.put("created_at",time);row.put("updated_at",time);db.insertOrThrow("cases",null,row);
      appendEvent(db,id,"case_created",name+" | severity="+sev,time);db.setTransactionSuccessful();
      title.setText("");description.setText("");Toast.makeText(this,"Opprettet "+id,Toast.LENGTH_LONG).show();
    }catch(Exception e){Toast.makeText(this,"Kunne ikke opprette saken.",Toast.LENGTH_SHORT).show();}
    finally{db.endTransaction();}
    refresh();
  }
  private void appendEvent(SQLiteDatabase db,String id,String type,String detail,String time){
    String previous="0000000000000000000000000000000000000000000000000000000000000000";
    try(Cursor c=db.rawQuery("SELECT event_hash FROM case_events ORDER BY event_id DESC LIMIT 1",null)){if(c.moveToFirst())previous=c.getString(0);}
    String hash=sha256(id+"|"+type+"|"+detail+"|"+time+"|"+previous);
    android.content.ContentValues event=new android.content.ContentValues();event.put("case_id",id);event.put("event_type",type);event.put("detail",detail);event.put("created_at",time);event.put("previous_hash",previous);event.put("event_hash",hash);db.insertOrThrow("case_events",null,event);
  }
  private String sha256(String value){try{byte[] bytes=MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8));StringBuilder out=new StringBuilder();for(byte b:bytes)out.append(String.format(Locale.US,"%02x",b));return out.toString();}catch(Exception e){return "";}}
  private void refresh(){
    StringBuilder out=new StringBuilder();SQLiteDatabase db=helper.getReadableDatabase();
    try(Cursor c=db.rawQuery("SELECT case_id,title,severity,status,created_at FROM cases ORDER BY updated_at DESC",null)){
      if(!c.moveToFirst())out.append("Ingen saker ennå. Opprett en lokal sak ovenfor.");
      else do{out.append(c.getString(1)).append("\n").append(c.getString(0)).append(" · ").append(c.getString(2).toUpperCase(Locale.ROOT)).append(" · ").append(c.getString(3)).append("\n").append(c.getString(4)).append("\n\n");}while(c.moveToNext());
    }
    list.setText(out.toString());
  }
  private void showAudit(){
    StringBuilder out=new StringBuilder();SQLiteDatabase db=helper.getReadableDatabase();
    try(Cursor c=db.rawQuery("SELECT event_id,case_id,event_type,detail,created_at,event_hash FROM case_events ORDER BY event_id DESC LIMIT 100",null)){
      while(c.moveToNext())out.append("#").append(c.getLong(0)).append(" ").append(c.getString(1)).append("\n").append(c.getString(2)).append(" · ").append(c.getString(4)).append("\n").append(c.getString(3)).append("\nSHA256 ").append(c.getString(5)).append("\n\n");
    }
    new AlertDialog.Builder(this).setTitle("Lokal revisjonslogg").setMessage(out.length()==0?"Ingen hendelser.":out.toString()).setPositiveButton("Lukk",null).show();
  }
  @Override protected void onDestroy(){if(helper!=null)helper.close();super.onDestroy();}
  private class CasesDb extends SQLiteOpenHelper{
    CasesDb(){super(IncidentActivity.this,"skynet_cases.db",null,1);}
    @Override public void onCreate(SQLiteDatabase db){
      db.execSQL("CREATE TABLE cases(case_id TEXT PRIMARY KEY,title TEXT NOT NULL,description TEXT NOT NULL,severity TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)");
      db.execSQL("CREATE TABLE case_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT,case_id TEXT NOT NULL,event_type TEXT NOT NULL,detail TEXT NOT NULL,created_at TEXT NOT NULL,previous_hash TEXT NOT NULL,event_hash TEXT NOT NULL)");
    }
    @Override public void onUpgrade(SQLiteDatabase db,int oldVersion,int newVersion){}
  }
}

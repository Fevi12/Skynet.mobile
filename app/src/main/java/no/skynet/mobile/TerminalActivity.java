package no.skynet.mobile;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.os.Environment;
import android.graphics.Color;
import android.widget.*;
import java.io.File;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class TerminalActivity extends Activity {
  private LinearLayout output;
  private EditText command;
  private int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
  private void line(String text){
    TextView v=new TextView(this); v.setText(text); v.setTextColor(Color.rgb(120,255,155));
    v.setTextSize(13); v.setPadding(0,dp(3),0,dp(3)); output.addView(v);
  }
  @Override public void onCreate(Bundle b){
    super.onCreate(b);
    LinearLayout root=new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL);
    root.setPadding(dp(14),dp(12),dp(14),dp(14)); root.setBackgroundColor(Color.rgb(3,8,12));
    TextView title=new TextView(this); title.setText("SKYNET TERMINAL"); title.setTextColor(Color.WHITE); title.setTextSize(22); root.addView(title);
    TextView subtitle=new TextView(this); subtitle.setText("App-scoped diagnostics · no root · allow-listed commands only"); subtitle.setTextColor(Color.LTGRAY); root.addView(subtitle);
    ScrollView scroll=new ScrollView(this); output=new LinearLayout(this); output.setOrientation(LinearLayout.VERTICAL); output.setPadding(dp(8),dp(8),dp(8),dp(8)); scroll.addView(output);
    root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1f));
    LinearLayout row=new LinearLayout(this);
    command=new EditText(this); command.setSingleLine(true); command.setTextColor(Color.WHITE); command.setHintTextColor(Color.GRAY); command.setHint("help, pwd, ls, date, device, storage, clear");
    row.addView(command,new LinearLayout.LayoutParams(0,dp(52),1f));
    Button run=new Button(this); run.setText("Kjør"); run.setOnClickListener(v->execute()); row.addView(run);
    root.addView(row);
    Button back=new Button(this); back.setText("Tilbake"); back.setOnClickListener(v->finish()); root.addView(back);
    setContentView(root);
    line("SKYNET local terminal · session started");
    line("Skriv help for tilgjengelige kommandoer.");
  }
  private void execute(){
    String cmd=command.getText().toString().trim().toLowerCase(Locale.ROOT); command.setText("");
    line("skynet@android:~$ "+cmd);
    switch(cmd){
      case "help":
        line("help | pwd | ls | date | device | storage | clear");
        line("Denne terminalen er en sikker diagnostikkflate, ikke en full Linux-shell.");
        break;
      case "pwd": line(getFilesDir().getAbsolutePath()); break;
      case "ls":
        File[] files=getFilesDir().listFiles();
        if(files==null || files.length==0) line("(tom app-mappe)");
        else for(File f:files) line((f.isDirectory()?"[DIR] ":"[FILE] ")+f.getName());
        break;
      case "date": line(new SimpleDateFormat("yyyy-MM-dd HH:mm:ss Z",Locale.ROOT).format(new Date())); break;
      case "device":
        line("Android "+Build.VERSION.RELEASE+" · SDK "+Build.VERSION.SDK_INT);
        line(Build.MANUFACTURER+" "+Build.MODEL);
        line("App UID: "+android.os.Process.myUid());
        break;
      case "storage":
        line("App files: "+getFilesDir().getAbsolutePath());
        line("External storage state: "+Environment.getExternalStorageState());
        line("Free app volume bytes: "+getFilesDir().getUsableSpace());
        break;
      case "clear": output.removeAllViews(); break;
      case "": break;
      default: line("Avvist: kommandoen er ikke på tillatelseslisten. Skriv help.");
    }
  }
}

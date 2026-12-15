while (true)
  line = input("", "s");
  if (strcmp(line, "quit"))
    break;
  endif
  result = eval(line);
  printf("%.17g\n", result);
  fflush(stdout);
endwhile

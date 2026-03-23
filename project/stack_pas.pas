library stack_pas;

{$mode objfpc}{$H+}

uses
  ctypes;

type
  PNode = ^TNode;
  TNode = record
    data: cint;
    next: PNode;
  end;

  PStack = ^TStack;
  TStack = record
    top: PNode;
  end;

function create_stack: PStack; cdecl; export;
var
  stack: PStack;
begin
  stack := allocmem(SizeOf(TStack));
  if stack <> nil then
    stack^.top := nil;
  create_stack := stack;
end;

procedure delete_stack(stack: PStack); cdecl; export;
var
  temp: PNode;
begin
  if stack = nil then exit;

  while stack^.top <> nil do
  begin
    temp := stack^.top;
    stack^.top := stack^.top^.next;
    freemem(temp);
  end;

  freemem(stack);
end;

function is_empty(stack: PStack): cint; cdecl; export;
begin
  if stack = nil then
    is_empty := 1
  else if stack^.top = nil then
    is_empty := 1
  else
    is_empty := 0;
end;

function push(stack: PStack; value: cint): cint; cdecl; export;
var
  newNode: PNode;
begin
  if stack = nil then exit(-1);

  newNode := allocmem(SizeOf(TNode));
  if newNode = nil then exit(-2);

  newNode^.data := value;
  newNode^.next := stack^.top;
  stack^.top := newNode;

  push := 0;
end;

function pop(stack: PStack; resultPtr: pcint): cint; cdecl; export;
var
  temp: PNode;
begin
  if (stack = nil) or (is_empty(stack) = 1) then exit(-1);

  temp := stack^.top;
  resultPtr^ := temp^.data;

  stack^.top := stack^.top^.next;
  freemem(temp);

  pop := 0;
end;

function peek(stack: PStack; resultPtr: pcint): cint; cdecl; export;
begin
  if (stack = nil) or (is_empty(stack) = 1) then exit(-1);

  resultPtr^ := stack^.top^.data;
  peek := 0;
end;

function get_size(stack: PStack): cint; cdecl; export;
var
  count: cint;
  current: PNode;
begin
  if stack = nil then exit(0);

  count := 0;
  current := stack^.top;

  while current <> nil do
  begin
    Inc(count);
    current := current^.next;
  end;

  get_size := count;
end;

function get_all_elements(stack: PStack; sizePtr: pcint): pcint; cdecl; export;
var
  elements: pcint;
  i: cint;
  current: PNode;
begin
  if stack = nil then
  begin
    sizePtr^ := 0;
    exit(nil);
  end;

  sizePtr^ := get_size(stack);
  if sizePtr^ = 0 then exit(nil);

  elements := allocmem(sizePtr^ * SizeOf(cint));
  if elements = nil then exit(nil);

  current := stack^.top;
  for i := 0 to sizePtr^ - 1 do
  begin
    elements[i] := current^.data;
    current := current^.next;
  end;

  get_all_elements := elements;
end;

procedure free_elements(elements: pcint); cdecl; export;
begin
  if elements <> nil then
    freemem(elements);
end;

procedure clear_stack(stack: PStack); cdecl; export;
var
  temp: PNode;
begin
  if stack = nil then exit;

  while stack^.top <> nil do
  begin
    temp := stack^.top;
    stack^.top := stack^.top^.next;
    freemem(temp);
  end;
end;

exports
  create_stack,
  delete_stack,
  is_empty,
  push,
  pop,
  peek,
  get_size,
  get_all_elements,
  free_elements,
  clear_stack;

begin
end.
